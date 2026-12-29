INSERT INTO risikoer (tittel, beskrivelse, sannsynlighet, konsekvens, status) VALUES
('Phishing mot ansatte', 'Ansatte lurt til å oppgi passord', 4, 4, 'Åpen'),
('Tap av backup', 'Backup feiler uten at noen oppdager det', 2, 5, 'Åpen'),
('Utdaterte systemer', 'Programvare uten sikkerhetsoppdateringer', 4, 3, 'Under behandling'),
('Svak passordpolicy', 'Enkle passord uten flerfaktor', 3, 4, 'Åpen'),
('Strømbrudd i serverrom', 'Ingen reservestrøm', 2, 3, 'Akseptert'),
('Tapt bærbar PC', 'Ukryptert disk på avveie', 3, 3, 'Under behandling'),
('Leverandør går konkurs', 'Kritisk tjeneste uten alternativ', 1, 4, 'Akseptert'),
('Uautorisert tilgang', 'For brede tilgangsrettigheter', 3, 5, 'Åpen');

INSERT INTO tiltak (tittel, ansvarlig, frist, risiko_id) VALUES
('Phishing-opplæring', 'IT-sjef', '2027-03-01', 1),
('Innfør flerfaktor', 'IT-sjef', '2027-02-15', 4),
('Test gjenoppretting av backup', 'Driftsleder', '2027-01-31', 2),
('Oppdatere servere', 'Driftsleder', '2027-02-28', 3),
('Kryptere disker', 'IT-sjef', '2027-02-01', 6),
('Gjennomgå tilgangsrettigheter', 'Sikkerhetsleder', '2027-03-15', 8);
