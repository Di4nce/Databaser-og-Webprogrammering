const vare = document.getElementById("vare")
const knapp = document.getElementById("leggTil")
const liste = document.getElementById("liste")

// console.log(vare)
// console.log(knapp)
// console.log(liste)

knapp.addEventListener("click", function () {
    // console.log(vare.value)
    if (vare.value.trim() === "") {
        return;
    }
    
    


    const nyttElement = document.createElement("li");   // legger nytt <li> i minnet
    nyttElement.textContent = vare.value;  // setter teksten
    const fjernKnapp = document.createElement("button");   // ny knapp i minnet
    fjernKnapp.textContent = "Fjern";                      // teksten på knappen
    nyttElement.appendChild(fjernKnapp);                   // legg knappen inni <li>
    fjernKnapp.addEventListener("click", function () {
        nyttElement.remove();                              // fjerner <li> fra siden
    });
    liste.appendChild(nyttElement);         // legger det til i <ul>
    vare.value = "";

});

// vare.addEventListener("keydown", function (event) {
//     if (event.key == "Enter") {
//         if (vare.value.trim() === "") {
//         return;
//         }
//         const nyttElement = document.createElement("li");   // legger nytt <li> i minnet
//         nyttElement.textContent = vare.value;  // setter teksten
//         liste.appendChild(nyttElement);         // legger det til i <ul>
//         vare.value = "";
//     }
// });

