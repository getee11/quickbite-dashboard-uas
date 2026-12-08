import { createRoot } from "react-dom/client";
import Topography from "./app/components/Topography";
import "./topography-host.css";

const root = document.getElementById("topography-root");

if (root) {
  createRoot(root).render(
    <Topography
      color="#2fe0c8"
      lineCount={26}
      lineWidth={1.2}
      elevation={1}
      foreground={0.2}
      tilt={24}
      speed={0.25}
      direction="forward"
      glow={1}
      depthOfField={0.7}
      fog={0.35}
      hoverEffect="light"
      clickEffect="pulse"
      markers="dots"
      glitch={0.35}
      dpr={1}
      style={{ width: "100%", height: "100%" }}
    />,
  );
}
