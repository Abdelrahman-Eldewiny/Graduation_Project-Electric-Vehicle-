import React from "react";
import { NavLink } from "react-router-dom";
import {
  MdDashboard,
  MdLightbulb,
  MdVideocam,
  MdMusicNote,
} from "react-icons/md";
import './Navbar.css';

const navItems = [
  { label: "Data", icon: <MdDashboard size={23} />, path: "/" },
  { label: "Monitoring", icon: <MdLightbulb size={23} />, path: "/monitoring" },
  { label: "Parking", icon: <MdVideocam size={23} />, path: "/parking" },
  { label: "Music", icon: <MdMusicNote size={23} />, path: "/music" },
];

export default function Navbar() {
  return (
    <div className="navbar">
      {navItems.map((item) => (
        <NavLink
          to={item.path}
          key={item.label}
          className={({ isActive }) => `nav-btn${isActive ? " selected" : ""}`}
          end={item.path === "/"}
          style={{ textDecoration: "none" }}
        >
          <span className="nav-text-link">
            {item.icon}
            <span className="nav-label">{item.label}</span>
          </span>
        </NavLink>
      ))}
    </div>
  );
}