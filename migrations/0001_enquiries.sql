-- PROVE Commissioning: customer requests from the provecx.ca contact form
CREATE TABLE IF NOT EXISTS enquiries (
  id            INTEGER PRIMARY KEY AUTOINCREMENT,
  created_at    TEXT NOT NULL,
  updated_at    TEXT,
  name          TEXT NOT NULL,
  company       TEXT NOT NULL DEFAULT '',
  email         TEXT NOT NULL,
  phone         TEXT NOT NULL DEFAULT '',
  stage         TEXT NOT NULL DEFAULT '',
  building_type TEXT NOT NULL DEFAULT '',
  location      TEXT NOT NULL DEFAULT '',
  message       TEXT NOT NULL,
  status        TEXT NOT NULL DEFAULT 'new',
  notes         TEXT NOT NULL DEFAULT '',
  source_ip     TEXT NOT NULL DEFAULT '',
  user_agent    TEXT NOT NULL DEFAULT ''
);

CREATE INDEX IF NOT EXISTS idx_enquiries_created ON enquiries (created_at);
CREATE INDEX IF NOT EXISTS idx_enquiries_status  ON enquiries (status);
