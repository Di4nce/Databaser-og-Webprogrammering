# Sikkerhetsgjennomgang: risikoregister

## Omfang
Flask-app med MySQL. Brukere registrerer seg, logger inn og administrerer egne risikoer og tiltak.

## Vurderte trusler

| Trussel | Risiko uten tiltak | Tiltak i appen | Gjenstående risiko |
|---|---|---|---|
| SQL-injeksjon | Høy | Parameteriserte spørringer (`%s`) | Lav |
| XSS | Høy | Jinja escaper tekst, `textContent` i JavaScript | Lav |
| Lagring av passord | Høy | Hash med salt (Werkzeug), passordlengde minst 8 | Lav |
| Tilgang til andres data (IDOR) | Høy | Alle spørringer filtrerer på `bruker_id` fra session, 404 ved feil eier | Lav |
| CSRF | Middels | Eget token i session og skjema, sjekket før hver POST | Lav |
| Brute force | Middels | Sperre etter 5 feil i 15 minutter | Middels |
| Kapring av session | Middels | `HttpOnly`, `SameSite=Lax`, hemmelig nøkkel i miljøvariabel | Middels |
| Debug-modus i produksjon | Høy | Styres av miljøvariabel, av som standard | Lav |
| Hemmeligheter i GitHub | Høy | `.env` i `.gitignore` | Lav |

## Kjente begrensninger
- Ingen HTTPS lokalt; `Secure`-flagg på cookie og HTTPS kreves ved publisering.
- Sperre mot brute force ligger i minnet og nullstilles ved omstart.
- Databasebrukeren har full tilgang til databasen; bør begrenses til SELECT, INSERT, UPDATE, DELETE.
- Ingen logging av sikkerhetshendelser, ingen flerfaktor, ingen passord-tilbakestilling.