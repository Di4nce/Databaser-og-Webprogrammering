CREATE TABLE brukere (
    id INT AUTO_INCREMENT PRIMARY KEY,
    brukernavn VARCHAR(50) NOT NULL UNIQUE,
    passord_hash VARCHAR(255) NOT NULL
);

CREATE TABLE risikoer (
    id INT AUTO_INCREMENT PRIMARY KEY,
    tittel VARCHAR(100) NOT NULL,
    beskrivelse TEXT,
    sannsynlighet TINYINT NOT NULL CHECK (sannsynlighet BETWEEN 1 AND 5),
    konsekvens TINYINT NOT NULL CHECK (konsekvens BETWEEN 1 AND 5),
    score TINYINT GENERATED ALWAYS AS (sannsynlighet * konsekvens) STORED,
    status VARCHAR(20) NOT NULL DEFAULT 'Åpen',
    bruker_id INT NOT NULL,
    FOREIGN KEY (bruker_id) REFERENCES brukere(id) ON DELETE CASCADE
);

CREATE TABLE tiltak (
    id INT AUTO_INCREMENT PRIMARY KEY,
    tittel VARCHAR(100) NOT NULL,
    ansvarlig VARCHAR(100),
    frist DATE,
    risiko_id INT NOT NULL,
    FOREIGN KEY (risiko_id) REFERENCES risikoer(id) ON DELETE CASCADE
);