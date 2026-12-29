import { startFilm } from "./film/film";
import { startSections } from "./sections/sections";
import { startPage } from "./ui/page";

const nav = startPage();
const filmRoot = document.getElementById("film");

// Film and sections start together; a failure in one must not stop the other
if (filmRoot) {
  startFilm(filmRoot, nav).catch((error) => console.error("film", error));
}
startSections().catch((error) => console.error("sections", error));
