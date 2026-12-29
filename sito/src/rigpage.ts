import { startRigFilm } from "./rig/film";
import { startPage } from "./ui/page";

const nav = startPage();
const filmRoot = document.getElementById("film");

if (filmRoot) {
  startRigFilm(filmRoot, nav).catch((error) => console.error("rig", error));
}
