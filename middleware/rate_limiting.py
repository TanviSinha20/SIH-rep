"""
Rate limiting middleware for Smart Tourist Safety System
Handles request rate limiting and DDoS protection
"""

from fastapi import Request, Response, HTTPException, status
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.types import ASGIApp
import time
import asyncio
from typing import Dict, List, Optional
from collections import defaultdict, deque
import os
from dotenv import load_dotenv

load_dotenv()

class RateLimitMiddleware(BaseHTTPMiddleware):
    """Rate limiting middleware for API protection"""
    
    def __init__(self, app: ASGIApp):
        super().__init__(app)
        
        # Rate limiting configuration
        self.rate_limits = {
            "default": {"requests": 100, "window": 3600},  # 100 requests per hour
            "auth": {"requests": 10, "window": 300},  # 10 requests per 5 minutes
            "sos": {"requests": 5, "window": 300},  # 5 SOS requests per 5 minutes
            "location": {"requests": 60, "window": 60},  # 60 location updates per minute
            "ai_analysis": {"requests": 20, "window": 3600},  # 20 AI analyses per hour
        }
        
        # Request tracking
        self.request_counts = defaultdict(lambda: defaultdict(deque))
        self.blocked_ips = set()
        self.rate_limit_violations = defaultdict(int)
        
        # Cleanup task
        self.cleanup_interval = 300  # 5 minutes
        self.last_cleanup = time.time()
    
    async def dispatch(self, request: Request, call_next):
        """Process incoming requests with rate limiting"""
        try:
            # Get client identifier
            client_id = self.get_client_identifier(request)
            
            # Check if client is blocked
            if client_id in self.blocked_ips:
                return JSONResponse(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    content={
                        "error": "Rate limit exceeded",
                        "message": "Your IP has been temporarily blocked due to excessive requests",
                        "retry_after": 3600
                    },
                    headers={"Retry-After": "3600"}
                )
            
            # Determine rate limit type based on endpoint
            rate_limit_type = self.get_rate_limit_type(request)
            
            # Check rate limit
            if not await self.check_rate_limit(client_id, rate_limit_type):
                await self.handle_rate_limit_violation(client_id, rate_limit_type)
                
                # Get retry after time
                retry_after = self.get_retry_after_time(client_id, rate_limit_type)
                
                return JSONResponse(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    content={
                        "error": "Rate limit exceeded",
                        "message": f"Too many {rate_limit_type} requests. Please try again later.",
                        "retry_after": retry_after
                    },
                    headers={"Retry-After": str(retry_after)}
                )
            
            # Record request
            await self.record_request(client_id, rate_limit_type)
            
            # Cleanup old data periodically
            await self.cleanup_old_data()
            
            # Process request
            response = await call_next(request)
            
            # Add rate limit headers
            response = self.add_rate_limit_headers(response, client_id, rate_limit_type)
            
            return response
            
        except Exception as e:
            print(f"Rate limiting error: {str(e)}")
            # Don't block requests due to rate limiting errors
            return await call_next(request)
    
    def get_client_identifier(self, request: Request) -> str:
        """Get unique client identifier"""
        # Try to get user ID from JWT token if available
        auth_header = request.headers.get("authorization")
        if auth_header and auth_header.startswith("Bearer "):
            try:
                # In a real implementation, you would decode the JWT here
                # For now, we'll use IP + user agent as fallback
                pass
            except:
                pass
        
        # Fallback to IP + User Agent
        client_ip = self.get_client_ip(request)
        user_agent = request.headers.get("user-agent", "")
        
        # Create a hash of IP + User Agent for better privacy
        identifier = f"{client_ip}:{hash(user_agent) % 10000}"
        return identifier
    
    def get_client_ip(self, request: Request) -> str:
        """Extract client IP address"""
        # Check for forwarded headers
        forwarded_for = request.headers.get("x-forwarded-for")
        if forwarded_for:
            return forwarded_for.split(",")[0].strip()
        
        real_ip = request.headers.get("x-real-ip")
        if real_ip:
            return real_ip
        
        if hasattr(request.client, "host"):
            return request.client.host
        
        return "unknown"
    
    def get_rate_limit_type(self, request: Request) -> str:
        """Determine rate limit type based on request path"""
        path = request.url.path.lower()
        
        if "/auth/" in path:
            return "auth"
        elif "/sos/" in path or "panic-button" in path:
            return "sos"
        elif "/geofencing/update-location" in path:
            return "location"
        elif "/ai-monitoring/" in path:
            return "ai_analysis"
        else:
            return "default"
    
    async def check_rate_limit(self, client_id: str, rate_limit_type: str) -> bool:
        """Check if client has exceeded rate limit"""
        if rate_limit_type not in self.rate_limits:
            rate_limit_type = "default"
        
        limit_config = self.rate_limits[rate_limit_type]
        max_requests = limit_config["requests"]
        window_seconds = limit_config["window"]
        
        current_time = time.time()
        cutoff_time = current_time - window_seconds
        
        # Get request history for this client and rate limit type
        request_history = self.request_counts[client_id][rate_limit_type]
        
        # Remove old requests outside the window
        while request_history and request_history[0] < cutoff_time:
            request_history.popleft()
        
        # Check if under limit
        return len(request_history) < max_requests
    
    async def record_request(self, client_id: str, rate_limit_type: str):
        """Record a request for rate limiting"""
        current_time = time.time()
        self.request_counts[client_id][rate_limit_type].append(current_time)
    
    async def handle_rate_limit_violation(self, client_id: str, rate_limit_type: str):
        """Handle rate limit violation"""
        self.rate_limit_violations[client_id] += 1
        
        # Block client if too many violations
        if self.rate_limit_violations[client_id] > 5:
            self.blocked_ips.add(client_id)
            print(f"🚨 Client {client_id} blocked due to excessive rate limit violations")
    
    def get_retry_after_time(self, client_id: str, rate_limit_type: str) -> int:
        """Get retry after time in seconds"""
        if rate_limit_type not in self.rate_limits:
            rate_limit_type = "default"
        
        window_seconds = self.rate_limits[rate_limit_type]["window"]
        
        # Get oldest request in current window
        request_history = self.request_counts[client_id][rate_limit_type]
        if request_history:
            oldest_request = request_history[0]
            retry_after = int(oldest_request + window_seconds - time.time())
            return max(1, retry_after)
        
        return window_seconds
    
    def add_rate_limit_headers(self, response: Response, client_id: str, rate_limit_type: str) -> Response:
        """Add rate limit information to response headers"""
        if rate_limit_type not in self.rate_limits:
            rate_limit_type = "default"
        
        limit_config = self.rate_limits[rate_limit_type]
        max_requests = limit_config["requests"]
        window_seconds = limit_config["window"]
        
        # Count current requests in window
        current_time = time.time()
        cutoff_time = current_time - window_seconds
        request_history = self.request_counts[client_id][rate_limit_type]
        
        # Remove old requests
        while request_history and request_history[0] < cutoff_time:
            request_history.popleft()
        
        remaining_requests = max(0, max_requests - len(request_history))
        
        # Add headers
        response.headers["X-RateLimit-Limit"] = str(max_requests)
        response.headers["X-RateLimit-Remaining"] = str(remaining_requests)
        response.headers["X-RateLimit-Reset"] = str(int(current_time + window_seconds))
        response.headers["X-RateLimit-Type"] = rate_limit_type
        
        return response
    
    async def cleanup_old_data(self):
        """Clean up old rate limiting data"""
        current_time = time.time()
        
        # Only cleanup every 5 minutes
        if current_time - self.last_cleanup < self.cleanup_interval:
            return
        
        self.last_cleanup = current_time
        
        # Clean up old request counts
        for client_id in list(self.request_counts.keys()):
            for rate_limit_type in list(self.request_counts[client_id].keys()):
                request_history = self.request_counts[client_id][rate_limit_type]
                
                # Remove requests older than 1 hour
                cutoff_time = current_time - 3600
                while request_history and request_history[0] < cutoff_time:
                    request_history.popleft()
                
                # Remove empty entries
                if not request_history:
                    del self.request_counts[client_id][rate_limit_type]
            
            # Remove empty client entries
            if not self.request_counts[client_id]:
                del self.request_counts[client_id]
        
        # Clean up old violations (older than 24 hours)
        cutoff_time = current_time - 86400
        for client_id in list(self.rate_limit_violations.keys()):
            # Reset violations after 24 hours
            if client_id in self.blocked_ips:
                # Unblock after 24 hours
                self.blocked_ips.discard(client_id)
                del self.rate_limit_violations[client_id]
    
    def get_rate_limit_stats(self) -> Dict:
        """Get rate limiting statistics"""
        total_requests = sum(
            len(history)
            for client_requests in self.request_counts.values()
            for history in client_requests.values()
        )
        
        return {
            "total_active_clients": len(self.request_counts),
            "total_requests_tracked": total_requests,
            "blocked_clients": len(self.blocked_ips),
            "rate_limit_violations": len(self.rate_limit_violations),
            "rate_limits_configured": len(self.rate_limits)
        }
    
    def unblock_client(self, client_id: str) -> bool:
        """Manually unblock a client"""
        if client_id in self.blocked_ips:
            self.blocked_ips.remove(client_id)
            if client_id in self.rate_limit_violations:
                del self.rate_limit_violations[client_id]
            return True
        return False
    
    def update_rate_limit(self, rate_limit_type: str, requests: int, window: int):
        """Update rate limit configuration"""
        self.rate_limits[rate_limit_type] = {
            "requests": requests,
            "window": window
        }
