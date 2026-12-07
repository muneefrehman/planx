-- Spring Modulith event publication registry.
-- Stores events sent between modules so that failed listeners can be retried.

CREATE TABLE event_publication (
    id                     UUID                     NOT NULL PRIMARY KEY,
    listener_id            TEXT                     NOT NULL,
    event_type             TEXT                     NOT NULL,
    serialized_event       TEXT                     NOT NULL,
    publication_date       TIMESTAMP WITH TIME ZONE NOT NULL,
    completion_date        TIMESTAMP WITH TIME ZONE,
    last_resubmission_date TIMESTAMP WITH TIME ZONE,
    completion_attempts    INT                      NOT NULL DEFAULT 0,
    status                 TEXT
);

CREATE INDEX event_publication_completion_date_idx ON event_publication (completion_date);
CREATE INDEX event_publication_status_idx ON event_publication (status);
