import { NavLink, Link } from "react-router";
import logo from "../assets/logo-harrington.png";

export default function NavBar() {
  const base   = "px-4 py-2 rounded-xl transition";
  const active = "bg-white/20 text-white font-semibold";
  const idle   = "text-white/80 hover:text-white";

  return (
    <header className="sticky top-0 z-50">
      {/* force brand teal regardless of config */}
      <div className="w-full bg-[#27C2B5] shadow text-white">
        <nav className="max-w-6xl mx-auto flex items-center justify-between px-4 py-3">
          <Link to="/" className="flex items-center gap-3">
            <img src={logo} alt="Harrington Housing" className="h-10 drop-shadow" />
          </Link>

          <div className="flex items-center gap-1">
            <NavLink to="/" end className={({isActive}) => `${base} ${isActive?active:idle}`}>Home</NavLink>
            <NavLink to="/about"   className={({isActive}) => `${base} ${isActive?active:idle}`}>About</NavLink>
            <NavLink to="/contact" className={({isActive}) => `${base} ${isActive?active:idle}`}>Contact</NavLink>
          </div>
        </nav>
      </div>
    </header>
  );
}
