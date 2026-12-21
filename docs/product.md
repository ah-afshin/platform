# Product Scope

The project currently has one owner who delegates most engineering work to different models. The initial audience is in Iran, and the runtime infrastructure will be hosted in Iran. The initial estimate is up to about 1,000 accounts. Concurrent rooms and the proportion of users with microphones and cameras have yet to be measured. Load planning should include tests with a 100-person room and with multiple rooms. The estimate carries no capacity guarantee.

## Commercial release

- Guests can see published courses, instructors, prerequisites, syllabi, session schedules, time zones, final prices, and cancellation terms before paying.
- Users can create an account, verify ownership of the chosen contact channel, sign in, and recover the account. They can see their purchase history, receipts, and classes.
- Students purchase a specific offering. After server-side confirmation, they gain access only to sessions for that offering. An unsuccessful return from the payment gateway has a follow-up path.
- Instructors are invited and approved. They draft their courses and enter session times. An administrator approves publication. Instructors see only the roster information necessary for their own classes and manage their sessions.
- Administrators use the internal panel to manage instructors, publishing, capacity, cancellations, payment discrepancies, refunds, and instructor share reports. Sensitive actions are auditable.
- Support has a domestic contact channel and procedures for pending payments and class disruptions. Financial authority is withheld from support by default.

## Release boundary

The first launch covers live classes only, with a limited set of instructors and controlled settlement. Public instructor applications, automated multi-vendor settlement, recorded video, exams, certificates, hardware-board labs, forums, a store, and subscriptions are deferred. Recording is off by default. Review consent, retention, access, and storage costs before enabling it.

Initial monitoring covers enrollment success, payment verification rate, unresolved payments, classroom join success, and recovery time. Set service commitment thresholds after measurement and budget approval.
