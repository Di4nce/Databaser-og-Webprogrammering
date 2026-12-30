const velger = document.getElementById("statusvelger");
const liste = document.getElementById("filtrert");

async function hentRisikoer() {
    const status = velger.value;
    const url = status
        ? `/api/risikoer?status=${encodeURIComponent(status)}`
        : "/api/risikoer";

    const svar = await fetch(url);
    if (!svar.ok) {
        liste.textContent = "Kunne ikke hente data.";
        return;
    }
    const data = await svar.json();

    liste.replaceChildren();
    for (const r of data) {
        const li = document.createElement("li");
        li.textContent = `${r.tittel} (score ${r.score})`;
        liste.appendChild(li);
    }
}

velger.addEventListener("change", hentRisikoer);
hentRisikoer();