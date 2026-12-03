CREATE TABLE IF NOT EXISTS subscriptions (
  uid TEXT PRIMARY KEY NOT NULL,
  stripe_customer_id TEXT NOT NULL DEFAULT '',
  stripe_subscription_id TEXT NOT NULL DEFAULT '',
  plan TEXT NOT NULL,
  status TEXT NOT NULL,
  current_period_end INTEGER DEFAULT 0,
  updated_at INTEGER NOT NULL
);
CREATE UNIQUE INDEX IF NOT EXISTS subscriptions_stripe_id ON subscriptions (stripe_subscription_id) WHERE stripe_subscription_id <> '';
CREATE TABLE IF NOT EXISTS webhook_events (
  event_id TEXT PRIMARY KEY,
  processed INTEGER NOT NULL DEFAULT 0,
  received_at INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS checkout_limits (
  uid TEXT NOT NULL,
  hour INTEGER NOT NULL,
  attempts INTEGER NOT NULL DEFAULT 0,
  PRIMARY KEY (uid, hour)
);
