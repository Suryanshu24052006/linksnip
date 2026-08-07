import { useState } from "react";
import { useAuth } from "./context/AuthContext.jsx";
import Login from "./pages/Login.jsx";
import Signup from "./pages/Signup.jsx";
import Dashboard from "./pages/Dashboard.jsx";
import Analytics from "./pages/Analytics.jsx";

export default function App() {
  const { isAuthed } = useAuth();
  const [showSignup, setShowSignup] = useState(false);
  const [statsCode, setStatsCode] = useState(null); // which link's analytics to show

  if (!isAuthed) {
    return showSignup ? (
      <Signup onSwitch={() => setShowSignup(false)} />
    ) : (
      <Login onSwitch={() => setShowSignup(true)} />
    );
  }

  if (statsCode) {
    return <Analytics code={statsCode} onBack={() => setStatsCode(null)} />;
  }

  return <Dashboard onOpenStats={setStatsCode} />;
}
