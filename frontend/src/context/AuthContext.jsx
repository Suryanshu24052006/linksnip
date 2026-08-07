import { createContext, useContext, useState } from "react";
import { getToken, setToken as persist } from "../api";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [token, setTok] = useState(getToken());
  const login = (t) => { persist(t); setTok(t); };
  const logout = () => { persist(null); setTok(null); };
  return (
    <AuthContext.Provider value={{ token, isAuthed: !!token, login, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export const useAuth = () => useContext(AuthContext);
