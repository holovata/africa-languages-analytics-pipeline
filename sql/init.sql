CREATE TABLE countries (
    country_id SERIAL PRIMARY KEY,
    country_name VARCHAR(100) NOT NULL UNIQUE
);

CREATE TABLE language_families (
    family_id SERIAL PRIMARY KEY,
    family_name VARCHAR(100) NOT NULL UNIQUE
);

CREATE TABLE languages (
    language_id SERIAL PRIMARY KEY,
    language_name VARCHAR(100) NOT NULL UNIQUE,
    native_speakers BIGINT,
    family_id INTEGER REFERENCES language_families(family_id) ON DELETE SET NULL
);

CREATE TABLE language_country_map (
    language_id INTEGER REFERENCES languages(language_id) ON DELETE CASCADE,
    country_id INTEGER REFERENCES countries(country_id) ON DELETE CASCADE,
    PRIMARY KEY (language_id, country_id)
);

