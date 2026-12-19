const antall = document.getElementById("antall");
const knapp = document.getElementById("knapp");

// console.log(antall);  // til feilsøking i begynnelsen
// console.log(knapp);

let teller = 0;
knapp.addEventListener("click", function() {
    // console.log("Knappen blir trykket!")
    teller++;
    antall.textContent = teller;
});  // knapp er elementet, "click" er hendelsen vi lytter etter, function er koden som kjører hver gang hendelsen skjer.