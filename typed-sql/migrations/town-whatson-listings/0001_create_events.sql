-- `starts_on` is an ISO date, such as 2027-03-14, so text order is date order.
CREATE TABLE events (
	id TEXT PRIMARY KEY,
	town TEXT NOT NULL,
	title TEXT NOT NULL CHECK (length(title) > 0),
	starts_on TEXT NOT NULL,
	pence INTEGER NOT NULL CHECK (pence >= 0)
) STRICT;
