import React, { useState, useEffect } from "react";
import { BrowserRouter as Router, Routes, Route, Link, useNavigate } from "react-router-dom";

// --- Utility: simple i18n stub ---
const translations = {
  en: {
    welcome: "Travel Safe, Stay Connected",
    createId: "Create Digital ID",
    login: "Login with Digital ID",
    hello: "Hello",
  },
  hi: { welcome: "सुरक्षित यात्रा, जुड़े रहें", createId: "डिजिटल ID बनाएं", login: "डिजिटल ID से लॉगिन" },
  fr: { welcome: "Voyagez en sécurité, restez connecté", createId: "Créer une ID numérique", login: "Se connecter avec l'ID" },
  as: { welcome: "সুৰক্ষিত ভ্রমণ, সংযোগত থাকক", createId: "ডিজিটেল ID বনাওক", login: "ডিজিটেল ID ৰ সহায়ত লগইন" },
};

// --- Mock helpers ---
const uid = () => Math.random().toString(36).slice(2, 9);

// --- App ---
export default function App() {
  return (
    <Router>
      <div className="min-h-screen bg-gray-50 text-gray-800">
        <Routes>
          <Route path="/" element={<Onboarding />} />
          <Route path="/tourist" element={<TouristApp />} />
          <Route path="/admin" element={<TourismDeptDashboard />} />
          <Route path="/police" element={<PoliceDashboard />} />
          <Route path="*" element={<NotFound />} />
        </Routes>
      </div>
    </Router>
  );
}

function Onboarding() {
  const navigate = useNavigate();
  const [lang, setLang] = useState("en");
  const t = translations[lang];
  const [showCreate, setShowCreate] = useState(false);

  function createId(form) {
    if (!form.role) return alert("Please select a role");
    // Generate ID object
    const id = {
      id: uid(),
      name: form.name,
      contact: form.contact,
      nationality: form.nationality || "Unknown",
      emergencyContact: form.emergencyContact,
      adhaar: form.adhaar,
      role: form.role,
      createdAt: Date.now()
    };
    localStorage.setItem("digitalId", JSON.stringify(id));
    localStorage.setItem("loggedInUser", JSON.stringify(id));

    // Show popup alert
    alert(`ID Generated!\nID: ${id.id}\nRole: ${id.role}`);

    // Navigate to page based on role
    if (form.role === "tourist") navigate("/tourist");
    else if (form.role === "police") navigate("/police");
    else if (form.role === "tourism") navigate("/admin");
  }

  function login() {
    const stored = JSON.parse(localStorage.getItem("digitalId"));
    if (stored) {
      localStorage.setItem("loggedInUser", JSON.stringify(stored));
      if (stored.role === "tourist") navigate("/tourist");
      else if (stored.role === "police") navigate("/police");
      else if (stored.role === "tourism") navigate("/admin");
    } else {
      alert("No Digital ID found. Please create one first.");
    }
  }

  return (
    <div className="flex flex-col min-h-screen">
      <header className="bg-[#2563EB] text-white p-4 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <ShieldLogo />
          <div>
            <h1 className="font-bold">Tourist Safety</h1>
            <p className="text-sm opacity-90">{t.welcome}</p>
          </div>
        </div>
        <select value={lang} onChange={(e) => setLang(e.target.value)} className="rounded p-1 text-gray-800">
          <option value="en">English</option>
          <option value="hi">Hindi</option>
          <option value="as">Assamese</option>
          <option value="fr">Français</option>
        </select>
      </header>

      <main className="flex-1 flex flex-col items-center justify-center px-6">
        <div className="bg-white shadow-md rounded-lg p-8 w-full max-w-xl text-center">
          <h2 className="text-2xl font-semibold mb-2">{t.welcome}</h2>
          <p className="mb-6 text-gray-600">Secure your travels with a Digital ID and live safety features.</p>

          <div className="flex gap-4 justify-center">
            <button onClick={() => setShowCreate(true)} className="px-6 py-3 rounded-full bg-[#22C55E] text-white font-semibold shadow">{t.createId}</button>
            <button onClick={login} className="px-6 py-3 rounded-full bg-[#F97316] text-white font-semibold shadow">{t.login}</button>
          </div>
        </div>
      </main>

      {showCreate && <CreateIdModal onClose={() => setShowCreate(false)} onCreate={createId} />}
    </div>
  );
}

function CreateIdModal({ onClose, onCreate }) {
  const [role, setRole] = useState("");
  const [name, setName] = useState("");
  const [contact, setContact] = useState("");
  const [nationality, setNationality] = useState("");
  const [emergencyContact, setEmergencyContact] = useState("");
  const [adhaar, setAdhaar] = useState("");

  function submit(e) {
    e.preventDefault();
    onCreate({ role, name, contact, nationality, emergencyContact, adhaar });
  }

  return (
    <div className="fixed inset-0 bg-black/40 flex items-center justify-center">
      <div className="bg-white rounded-lg p-6 w-full max-w-md overflow-y-auto max-h-[90vh]">
        <h3 className="text-lg font-semibold mb-4">Create Digital ID</h3>
        <form onSubmit={submit} className="space-y-3">
          <select required value={role} onChange={(e) => setRole(e.target.value)} className="w-full p-2 border rounded">
            <option value="">Select Role</option>
            <option value="tourist">Tourist</option>
            <option value="police">Police</option>
            <option value="tourism">Tourism Department</option>
          </select>
          <input required value={name} onChange={(e) => setName(e.target.value)} placeholder="Full Name" className="w-full p-2 border rounded" />
          <input required value={contact} onChange={(e) => setContact(e.target.value)} placeholder="Contact Number" className="w-full p-2 border rounded" />
          <input value={nationality} onChange={(e) => setNationality(e.target.value)} placeholder="Nationality" className="w-full p-2 border rounded" />
          <input required value={emergencyContact} onChange={(e) => setEmergencyContact(e.target.value)} placeholder="Emergency Contact" className="w-full p-2 border rounded" />
          <input required value={adhaar} onChange={(e) => setAdhaar(e.target.value)} placeholder="Aadhaar Card Number" className="w-full p-2 border rounded" />

          <div className="flex justify-end gap-2">
            <button type="button" onClick={onClose} className="px-4 py-2 rounded border">Cancel</button>
            <button type="submit" className="px-4 py-2 rounded bg-[#22C55E] text-white">Create</button>
          </div>
        </form>
      </div>
    </div>
  );
}


// --- Tourist App ---
function TouristApp() {
  const navigate = useNavigate();
  const user = JSON.parse(localStorage.getItem("loggedInUser")) || { name: "Guest" };
  const [activeTab, setActiveTab] = useState("home");
  const [itinerary, setItinerary] = useState(() => JSON.parse(localStorage.getItem("itinerary")) || []);
  const [gpsActive, setGpsActive] = useState(true);
  const [showGeoAlert, setShowGeoAlert] = useState(false);
  const [showAnomaly, setShowAnomaly] = useState(false);
  const [lang, setLang] = useState("en");

  useEffect(() => {
    localStorage.setItem("itinerary", JSON.stringify(itinerary));
  }, [itinerary]);

  // Simulate background AI check: if user deviates from activity for > 30 mins -> show anomaly
  useEffect(() => {
    const id = setInterval(() => {
      if (itinerary.length > 0 && Math.random() < 0.05) {
        setShowAnomaly(true);
      }
      if (Math.random() < 0.03) {
        setShowGeoAlert(true);
      }
    }, 5000);
    return () => clearInterval(id);
  }, [itinerary]);

  function addActivity(a) {
    setItinerary((s) => [...s, { ...a, id: uid(), status: "active" }]);
  }

  function updateActivity(id, patch) {
    setItinerary((s) => s.map((it) => (it.id === id ? { ...it, ...patch } : it)));
  }

  function panic() {
    // create an alert that would be picked up by admin dashboards
    const alert = { id: uid(), type: "SOS", user: user.name, time: Date.now(), coords: getFakeCoords() };
    const alerts = JSON.parse(localStorage.getItem("centralAlerts") || "[]");
    alerts.unshift(alert);
    localStorage.setItem("centralAlerts", JSON.stringify(alerts));
    alertUser("SOS sent. Authorities notified.");
  }

  function alertUser(msg) {
    alert(msg);
  }

  return (
    <div className="min-h-screen flex flex-col">
      <header className="bg-[#2563EB] text-white p-4 flex justify-between items-center">
        <div className="flex items-center gap-3">
          <ShieldLogo />
          <div>
            <div className="font-bold">Tourist Dashboard</div>
            <div className="text-sm opacity-90">Hello, {user.name}!</div>
          </div>
        </div>

        <div className="flex items-center gap-3">
          <select value={lang} onChange={(e) => setLang(e.target.value)} className="rounded p-1 text-gray-800">
            <option value="en">EN</option>
            <option value="hi">HI</option>
            <option value="as">AS</option>
            <option value="fr">FR</option>
          </select>
          <button onClick={() => { localStorage.removeItem("loggedInUser"); navigate('/'); }} className="text-sm underline">Logout</button>
        </div>
      </header>

      <main className="p-4 flex-1">
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <Card color="#2563EB" title="My Digital ID">
            <div className="text-sm">Name: {user.name}</div>
            <div className="text-sm">ID: {(user.id || '—')}</div>
            <div className="mt-2">
              <Link to="#" className="underline text-sm">View profile</Link>
            </div>
          </Card>

          <Card color="#22C55E" title="Safe Zones">
            <div className="text-sm">View nearby safe zones on the map.</div>
            <div className="mt-2">
              <button className="px-3 py-2 rounded bg-white text-gray-800" onClick={() => setActiveTab('map')}>Open Map</button>
            </div>
          </Card>

          <Card color="#F97316" title="Itinerary">
            <div className="text-sm">{itinerary.length} activities planned.</div>
            <div className="mt-2">
              <button onClick={() => setActiveTab('itinerary')} className="px-3 py-2 rounded bg-white text-gray-800">Manage</button>
            </div>
          </Card>

          <Card color="#DC2626" title="Panic Button">
            <div className="text-sm">Emergency access & SOS</div>
            <div className="mt-3 flex gap-2">
              <button onClick={panic} className="flex-1 py-3 rounded-full bg-[#DC2626] text-white font-bold text-lg shadow-lg">SOS</button>
            </div>
            <div className="mt-2 text-xs text-gray-700">Live GPS: <span className="font-mono">{gpsActive ? 'Active' : 'Off'}</span></div>
          </Card>
        </div>

        <div className="mt-6">
          {activeTab === 'home' && (
            <div>
              <h3 className="font-semibold mb-2">Quick actions</h3>
              <div className="flex gap-3 flex-wrap">
                <button onClick={() => setActiveTab('itinerary')} className="px-3 py-2 rounded bg-[#F97316] text-white">Open Itinerary</button>
                <button onClick={() => setShowGeoAlert(true)} className="px-3 py-2 rounded bg-[#FACC15]">Simulate Geo-Fence Alert</button>
                <button onClick={() => setShowAnomaly(true)} className="px-3 py-2 rounded bg-[#111827] text-white">Simulate Anomaly</button>
              </div>
            </div>
          )}

          {activeTab === 'itinerary' && (
            <ItineraryManager itinerary={itinerary} onAdd={addActivity} onUpdate={updateActivity} gpsActive={gpsActive} />
          )}

          {activeTab === 'map' && (
            <FakeMap onGeoBreach={() => setShowGeoAlert(true)} />
          )}
        </div>
      </main>

      <footer className="bg-white border-t p-3 flex justify-around text-gray-600">
        <button onClick={() => setActiveTab('home')} className="flex flex-col items-center">
          <NavIcon label="Home" small />
        </button>
        <button onClick={() => setActiveTab('map')} className="flex flex-col items-center">
          <NavIcon label="Map" small />
        </button>
        <button onClick={() => setActiveTab('alerts')} className="flex flex-col items-center">
          <NavIcon label="Alerts" small />
        </button>
        <button onClick={() => navigate('/police')} className="flex flex-col items-center">
          <NavIcon label="Profile" small />
        </button>
      </footer>

      {showGeoAlert && <GeoFenceAlert onClose={() => setShowGeoAlert(false)} onTurnBack={() => alert('Please move back to safe area.')} onNotify={() => alert('Authorities notified.')} />}
      {showAnomaly && <AnomalyPopup onClose={() => setShowAnomaly(false)} onSend={() => alert('Alert sent to authorities.')} />}
    </div>
  );
}

// --- Components ---
function Card({ color = '#2563EB', title, children }) {
  return (
    <div className="rounded-lg p-4 shadow-md bg-white" style={{ borderLeft: `6px solid ${color}` }}>
      <div className="font-semibold">{title}</div>
      <div className="mt-2 text-sm">{children}</div>
    </div>
  );
}

function ShieldLogo() {
  return (
    <div className="w-10 h-10 bg-white rounded-full flex items-center justify-center">
      <svg width="22" height="22" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <path d="M12 2l7 3v5c0 5-3.5 9.8-7 12-3.5-2.2-7-7-7-12V5l7-3z" fill="#2563EB"/>
        <path d="M9.5 11l2.5 3 3.5-5" stroke="#fff" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round" />
      </svg>
    </div>
  );
}

function NavIcon({ label, small }) {
  return (
    <div className={small ? 'text-xs text-gray-600' : 'text-sm text-gray-600'}>
      <div className="text-center">○</div>
      <div className="mt-1">{label}</div>
    </div>
  );
}

// --- Itinerary Manager ---
function ItineraryManager({ itinerary, onAdd, onUpdate, gpsActive }) {
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState({ title: '', time: '', location: '', notes: '' });

  function submit(e) {
    e.preventDefault();
    onAdd({ ...form, status: 'active' });
    setForm({ title: '', time: '', location: '', notes: '' });
    setShowForm(false);
  }

  return (
    <div>
      <div className="flex items-center justify-between">
        <h3 className="font-semibold">My Itinerary</h3>
        <div className="text-sm">GPS: <span className="font-mono">{gpsActive ? 'Active' : 'Off'}</span></div>
      </div>

      <div className="mt-3 space-y-3">
        {itinerary.length === 0 && <div className="text-sm text-gray-600">No activities yet. Add one.</div>}

        {itinerary.map((a) => (
          <div key={a.id} className={`p-3 rounded-lg ${a.status === 'completed' ? 'bg-[#22C55E]/20 line-through' : 'bg-white'} shadow` }>
            <div className="flex justify-between items-start">
              <div>
                <div className="font-semibold">{a.title || 'Untitled'}</div>
                <div className="text-xs text-gray-600">{a.time} • {a.location}</div>
                <div className="text-sm mt-2">{a.notes}</div>
              </div>
              <div className="flex flex-col gap-2">
                <button onClick={() => onUpdate(a.id, { status: 'completed' })} className="px-2 py-1 rounded bg-[#22C55E] text-white text-xs">Complete</button>
                <button onClick={() => onUpdate(a.id, { status: 'deleted' })} className="px-2 py-1 rounded bg-gray-200 text-xs">Delete</button>
              </div>
            </div>
          </div>
        ))}
      </div>

      <div className="mt-4">
        <button onClick={() => setShowForm((s) => !s)} className="px-3 py-2 rounded bg-[#2563EB] text-white">Add Activity</button>
      </div>

      {showForm && (
        <form onSubmit={submit} className="mt-3 bg-white p-3 rounded shadow space-y-2">
          <input required value={form.title} onChange={(e) => setForm({...form, title: e.target.value})} placeholder="Activity title" className="w-full p-2 border rounded" />
          <input value={form.time} onChange={(e) => setForm({...form, time: e.target.value})} placeholder="Time (e.g. 14:00)" className="w-full p-2 border rounded" />
          <input value={form.location} onChange={(e) => setForm({...form, location: e.target.value})} placeholder="Location" className="w-full p-2 border rounded" />
          <textarea value={form.notes} onChange={(e) => setForm({...form, notes: e.target.value})} placeholder="Notes" className="w-full p-2 border rounded" />
          <div className="flex justify-end gap-2">
            <button type="button" onClick={() => setShowForm(false)} className="px-3 py-2 rounded">Cancel</button>
            <button type="submit" className="px-3 py-2 rounded bg-[#22C55E] text-white">Add</button>
          </div>
        </form>
      )}
    </div>
  );
}

// --- Panic / Geo-Fence / Anomaly ---
function GeoFenceAlert({ onClose, onTurnBack, onNotify }) {
  return (
    <div className="fixed inset-0 bg-black/40 flex items-center justify-center">
      <div className="w-full max-w-lg bg-white rounded-lg p-4">
        <div className="bg-[#FACC15] p-3 rounded text-gray-900 font-semibold">You are entering a restricted area.</div>
        <div className="mt-3">Map shows unsafe zone highlighted. Please choose an action.</div>
        <div className="mt-4 flex gap-2 justify-end">
          <button onClick={onClose} className="px-3 py-2 rounded bg-white border">Close</button>
          <button onClick={onTurnBack} className="px-3 py-2 rounded bg-[#2563EB] text-white">Turn Back</button>
          <button onClick={onNotify} className="px-3 py-2 rounded bg-[#22C55E] text-white">Notify Authorities</button>
        </div>
      </div>
    </div>
  );
}

function AnomalyPopup({ onClose, onSend }) {
  return (
    <div className="fixed inset-0 bg-black/50 flex items-center justify-center">
      <div className="bg-[#111827] text-white rounded-lg p-5 w-full max-w-md">
        <div className="flex items-center gap-3">
          <div className="text-2xl font-bold">⚠️</div>
          <div>
            <div className="font-semibold">Deviation from itinerary for 30+ mins</div>
            <div className="text-sm opacity-80">AI detected unusual activity.</div>
          </div>
        </div>
        <div className="mt-4 flex gap-2 justify-end">
          <button onClick={onClose} className="px-3 py-2 rounded bg-[#22C55E]">Ignore</button>
          <button onClick={onSend} className="px-3 py-2 rounded bg-[#2563EB]">Send Alert</button>
        </div>
      </div>
    </div>
  );
}

// --- Fake Map ---
function FakeMap({ onGeoBreach }) {
  return (
    <div className="mt-3">
      <div className="h-72 rounded-lg bg-gradient-to-br from-blue-50 to-white border p-4 relative">
        <div className="absolute top-4 right-4 bg-white px-3 py-1 rounded shadow">Map (mock)</div>
        <div className="h-full flex items-center justify-center text-gray-500">[Map placeholder — replace with Mapbox/Leaflet]</div>
        <button onClick={onGeoBreach} className="absolute bottom-4 left-4 px-3 py-2 rounded bg-[#F97316] text-white">Trigger Geo-Fence</button>
      </div>
    </div>
  );
}

// --- Admin: Tourism Department ---
function TourismDeptDashboard() {
  const alerts = JSON.parse(localStorage.getItem("centralAlerts") || "[]");
  const tourists = JSON.parse(localStorage.getItem("itinerary") || "[]");
  return (
    <div className="min-h-screen">
      <header className="bg-[#2563EB] text-white p-4 flex justify-between items-center">
        <div className="font-bold">Tourism Safety Monitoring Dashboard</div>
        <div className="text-sm">Admin</div>
      </header>

      <div className="p-4 grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="p-4 bg-white rounded shadow">
          <div className="text-sm text-gray-500">Total Tourists</div>
          <div className="text-2xl font-bold">{tourists.length}</div>
        </div>
        <div className="p-4 bg-white rounded shadow">
          <div className="text-sm text-gray-500">Active Alerts</div>
          <div className="text-2xl font-bold">{alerts.length}</div>
        </div>
        <div className="p-4 bg-white rounded shadow">
          <div className="text-sm text-gray-500">Safe Zones</div>
          <div className="text-2xl font-bold">12</div>
        </div>
      </div>

      <div className="p-4">
        <h3 className="font-semibold mb-2">Recent Alerts</h3>
        <div className="space-y-2">
          {alerts.length === 0 && <div className="text-sm text-gray-500">No alerts yet.</div>}
          {alerts.map((a) => (
            <div key={a.id} className="p-3 rounded bg-white shadow flex justify-between items-center">
              <div>
                <div className="font-semibold">{a.type} • {a.user}</div>
                <div className="text-xs text-gray-500">{new Date(a.time).toLocaleString()}</div>
              </div>
              <div className="flex gap-2">
                <button className="px-3 py-1 rounded bg-[#2563EB] text-white">Acknowledge</button>
                <button className="px-3 py-1 rounded bg-[#22C55E] text-white">Dispatch</button>
              </div>
            </div>
          ))}
        </div>
      </div>

      <div className="p-4 text-sm text-gray-500">Sidebar: Heatmaps, Risk Zones, ID Verification — simplified demo</div>
    </div>
  );
}

// --- Police Dashboard ---
function PoliceDashboard() {
  const alerts = JSON.parse(localStorage.getItem("centralAlerts") || "[]");

  function createEFIR(alert) {
    const firs = JSON.parse(localStorage.getItem("efirs") || "[]");
    firs.unshift({ id: uid(), alert, status: 'Pending', createdAt: Date.now() });
    localStorage.setItem("efirs", JSON.stringify(firs));
    alert('e-FIR created');
  }

  return (
    <div className="min-h-screen">
      <header className="bg-[#2563EB] text-white p-4 flex justify-between items-center">
        <div className="font-bold">Tourist Safety Incident Response System</div>
        <div className="text-sm">Police</div>
      </header>

      <div className="p-4 grid grid-cols-1 md:grid-cols-2 gap-4">
        <div className="p-4 bg-white rounded shadow">
          <div className="text-sm text-gray-500">Active SOS</div>
          <div className="text-2xl font-bold">{alerts.filter(a => a.type === 'SOS').length}</div>
        </div>
        <div className="p-4 bg-white rounded shadow">
          <div className="text-sm text-gray-500">Pending e-FIRs</div>
          <div className="text-2xl font-bold">{(JSON.parse(localStorage.getItem('efirs')||'[]')).length}</div>
        </div>
      </div>

      <div className="p-4">
        <h3 className="font-semibold mb-2">Live Alerts</h3>
        {alerts.length === 0 && <div className="text-sm text-gray-500">No live alerts</div>}
        <div className="space-y-2">
          {alerts.map((a) => (
            <div key={a.id} className="p-3 rounded bg-white shadow flex justify-between items-center">
              <div>
                <div className="font-semibold">{a.type} • {a.user}</div>
                <div className="text-xs text-gray-500">{new Date(a.time).toLocaleString()}</div>
                <div className="text-xs text-gray-500">Coords: {a.coords.lat}, {a.coords.lng}</div>
              </div>
              <div className="flex gap-2">
                <button onClick={() => alert('Acknowledged')} className="px-3 py-1 rounded bg-[#2563EB] text-white">Acknowledge</button>
                <button onClick={() => { createEFIR(a); }} className="px-3 py-1 rounded bg-[#F97316] text-white">Generate e-FIR</button>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

function NotFound() {
  return (
    <div className="min-h-screen flex items-center justify-center">
      <div className="text-center">
        <h2 className="text-2xl font-bold">404 — Not Found</h2>
        <Link to="/" className="underline">Go home</Link>
      </div>
    </div>
  );
}

// --- Helpers ---
function getFakeCoords() {
  return { lat: (20 + Math.random() * 10).toFixed(4), lng: (72 + Math.random() * 10).toFixed(4) };
}