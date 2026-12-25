import Foundation

/// How the app presents one dataset: which columns make the row title, the headline number,
/// where it sits in Explore, and which site page it belongs to. Datasets the app doesn't know
/// yet still work through the generic fallback, so new site data shows up without an app update.
public struct DatasetSpec: Sendable {
    public enum Section: String, CaseIterable, Sendable, Identifiable {
        case whatYouPay = "What you pay"
        case whereItGoes = "Where it goes"
        case accountability = "Accountability"
        case peopleAndPay = "People and pay"
        case elections = "Elections and campaigns"
        case more = "More data"
        public var id: String { rawValue }
    }

    public let section: Section
    public let symbol: String
    public let titleKeys: [String]
    public let subtitleKeys: [String]
    public let detailKey: String?
    public let amountKeys: [String]
    public let dateKeys: [String]
    public let badgeKey: String?
    /// True when adding up the amount column is meaningful. Off everywhere for now: the site warns that contracts,
    /// change orders, FEMA projects and payments can overlap, so the app shows counts, not totals (CRA has its own rules).
    public let summable: Bool
    /// Columns that usually make good filters, in order.
    public let filterKeys: [String]
    public let page: String?

    public var pageURL: URL? { page.map { BayCountyClient.site.appendingPathComponent($0) } }

    init(_ section: Section, _ symbol: String, title: [String], subtitle: [String] = [], detail: String? = nil,
         amount: [String] = [], date: [String] = [], badge: String? = nil, summable: Bool = false,
         filters: [String] = [], page: String? = nil) {
        self.section = section; self.symbol = symbol; self.titleKeys = title; self.subtitleKeys = subtitle
        self.detailKey = detail; self.amountKeys = amount; self.dateKeys = date; self.badgeKey = badge
        self.summable = summable; self.filterKeys = filters; self.page = page
    }

    public static let known: [String: DatasetSpec] = [
        // What you pay
        "property-tax-rates": .init(.whatYouPay, "percent", title: ["authority"], subtitle: ["tax_year", "kind"],
                                    amount: ["levy"], date: ["tax_year"], filters: ["tax_year", "kind"], page: "public-money/tax-dollars"),
        "fees-assessments": .init(.whatYouPay, "doc.plaintext", title: ["name"], subtitle: ["government"], detail: "rate",
                                  amount: ["residential_single_family_amount"], filters: ["government", "category"], page: "public-money/fees-and-bills"),
        "utility-providers": .init(.whatYouPay, "bolt", title: ["provider"], subtitle: ["area_name", "service_label"], detail: "notes",
                                   badge: "service_label", filters: ["area_name", "service_label"], page: "utilities"),
        "utility-rates": .init(.whatYouPay, "drop", title: ["charge"], subtitle: ["area_name", "provider"], detail: "notes",
                               amount: ["amount"], badge: "service_label", filters: ["area_name", "service_label"], page: "utilities"),
        "trash-pickup": .init(.whatYouPay, "trash", title: ["provider"], subtitle: ["area_name", "service_label", "zone"], detail: "rule",
                              badge: "pickup_days", filters: ["area_name", "service_label"], page: "utilities"),
        "trash-holidays": .init(.whatYouPay, "calendar", title: ["holiday"], subtitle: ["area_name", "when_observed"], detail: "garbage",
                                filters: ["area_name"], page: "utilities"),
        "bed-tax-collections": .init(.whatYouPay, "bed.double", title: ["district"], subtitle: ["fy"], amount: ["amount"],
                                     date: ["date_end", "fy"], filters: ["district"], page: "public-money/tourist-tax"),
        "property-tax-exemptions": .init(.whatYouPay, "house", title: ["exemption"], subtitle: ["statute", "applies_to"],
                                         amount: ["value_exempted"], page: "public-money/exemptions"),
        // Where it goes
        "budget-detail": .init(.whereItGoes, "chart.pie", title: ["name"], subtitle: ["government", "level"], amount: ["amount"],
                               filters: ["government", "level"], page: "compare"),
        "budget-years": .init(.whereItGoes, "chart.bar.xaxis", title: ["name"], subtitle: ["government", "fy", "section"], amount: ["amount"],
                              filters: ["government", "fy", "basis", "section"], page: "public-money/budget-compare"),
        "checkbook-payments": .init(.whereItGoes, "checkmark.rectangle", title: ["payee"], subtitle: ["government", "description"], amount: ["amount"],
                                    date: ["paid_on"], summable: true, filters: ["government", "fiscal_year", "fund", "payee_kind"]),
        "budget-actuals": .init(.whereItGoes, "gauge.with.dots.needle.33percent", title: ["description", "account"], subtitle: ["government", "department", "as_of"],
                                amount: ["actual_ytd"], date: ["as_of"], filters: ["government", "fiscal_year", "department", "line_type"]),
        "government-years": .init(.whereItGoes, "calendar", title: ["government"], subtitle: ["fy", "budget_status"], detail: "budget_note",
                                  amount: ["budget_total"], filters: ["government", "fy"], page: "governments"),
        "budget-per-resident": .init(.whereItGoes, "person.2", title: ["service"], subtitle: ["government"],
                                     amount: ["per_resident"], filters: ["government", "service"], page: "compare"),
        "cra-payments": .init(.whereItGoes, "building.2", title: ["purpose"], subtitle: ["cra", "date_or_fy"], detail: "payee",
                              amount: ["amount"], date: ["date_end", "date_start"], badge: "status",
                              filters: ["cra", "status", "category", "district"], page: "public-money/cra-spending"),
        "cra-agencies": .init(.whereItGoes, "percent", title: ["cra"], subtitle: ["city", "base_year"], detail: "sunset_basis",
                              amount: ["increment_fy2025"], filters: ["city"], page: "public-money/cra-tax-increment"),
        "cra-increment-checks": .init(.whereItGoes, "checkmark.seal", title: ["figure"], subtitle: ["fiscal_year"],
                                      amount: ["official_figure", "estimate"], page: "public-money/cra-tax-increment"),
        "cra-tax-increment": .init(.whereItGoes, "chart.bar.xaxis", title: ["cra"], subtitle: ["fy", "basis"],
                                   amount: ["increment"], badge: "scenario", filters: ["cra", "scenario", "fy"], page: "public-money/cra-tax-increment"),
        "sales-tax-projects": .init(.whereItGoes, "road.lanes", title: ["name"], subtitle: ["government", "category"],
                                    amount: ["actual_cost", "programmed_cost", "promised_cost"], date: ["date_end"], badge: "status",
                                    filters: ["government", "category", "status"], page: "public-money/sales-tax-projects"),
        "development-projects": .init(.whereItGoes, "building.2", title: ["name"], subtitle: ["government", "description", "location"], detail: "size",
                                      date: ["applied_date", "approved_date"], badge: "status", filters: ["government", "status"], page: "development"),
        "housing-permits": .init(.whereItGoes, "house", title: ["area"], subtitle: ["period"], detail: "summary", amount: ["total_value"],
                                 date: ["year"], filters: ["area", "year"], page: "development"),
        "road-contracts": .init(.whereItGoes, "road.lanes", title: ["description"], subtitle: ["contractor", "contract_type"], detail: "roads",
                                amount: ["amount"], date: ["let_date"], badge: "status", filters: ["status", "contract_type"], page: "roads"),
        "road-work-program": .init(.whereItGoes, "calendar.badge.clock", title: ["description"], subtitle: ["phase", "work_type"], detail: "project_status",
                                   date: ["first_fiscal_year"], badge: "phase", filters: ["phase", "work_type", "project_status"], page: "roads"),
        "fema-michael-projects": .init(.whereItGoes, "hurricane", title: ["title"], subtitle: ["applicant", "category"],
                                       amount: ["federal_share", "eligible_amount"], date: ["last_obligated", "first_obligated"],
                                       badge: "status", filters: ["applicant", "status", "category"], page: "public-money/hurricane-michael"),
        // Accountability
        "contracts": .init(.accountability, "signature", title: ["vendor"], subtitle: ["government", "date"], detail: "purpose",
                           amount: ["amount"], date: ["date"], filters: ["government", "method"], page: "public-money/contracts"),
        "change-orders": .init(.accountability, "arrow.triangle.2.circlepath", title: ["project"], subtitle: ["vendor", "date"],
                               detail: "reason", amount: ["change_amount"], date: ["date"],
                               filters: ["government"], page: "public-money/contracts"),
        "emergency-purchases": .init(.accountability, "exclamationmark.triangle", title: ["purpose"], subtitle: ["vendor", "date"],
                                     detail: "basis", amount: ["amount"], date: ["date"],
                                     filters: ["government"], page: "public-money/contracts"),
        "accountability-projects": .init(.accountability, "checklist", title: ["project"], subtitle: ["government", "stage"],
                                         detail: "flags", amount: ["latest_figure", "project_total", "first_figure"], date: ["last_date"],
                                         badge: "stage", filters: ["government", "kind", "stage"], page: "public-money/accountability"),
        "accountability-events": .init(.accountability, "calendar.badge.clock", title: ["project"], subtitle: ["event", "date"],
                                       detail: "description", amount: ["amount"], date: ["sort_date"],
                                       filters: ["government", "event"], page: "public-money/accountability"),
        "savings-opportunities": .init(.accountability, "dollarsign.arrow.circlepath", title: ["title"], subtitle: ["government", "lever"],
                                       detail: "next_step", amount: ["savings_high", "in_play"], badge: "confidence",
                                       filters: ["government", "lever", "confidence"], page: "governments"),
        "savings-evidence": .init(.accountability, "doc.text.magnifyingglass", title: ["label"], subtitle: ["group_title"],
                                  detail: "paid_to", amount: ["amount", "compare"], filters: ["opportunity_id", "kind"],
                                  page: "governments"),
        "votes": .init(.accountability, "hand.raised", title: ["headline"], subtitle: ["board", "date"], detail: "summary",
                       amount: ["amount"], date: ["date"], badge: "tally", filters: ["board", "category", "outcome", "split"],
                       page: "public-money/votes"),
        "contract-dollar-totals": .init(.accountability, "dollarsign.square", title: ["member"], subtitle: ["gov_id", "yes_votes"],
                                        amount: ["yes_total"], filters: ["gov_id"], page: "people"),
        "member-contract-dollars": .init(.accountability, "dollarsign.square", title: ["headline"], subtitle: ["member", "date"],
                                         amount: ["amount"], date: ["date"], badge: "vote", filters: ["board", "member", "vote", "kind"], page: "people"),
        "contract-vote-dollars": .init(.accountability, "dollarsign.square", title: ["headline"], subtitle: ["board", "date"], detail: "not_counted_reason",
                                       amount: ["amount"], date: ["date"], badge: "kind", filters: ["board", "counted", "kind", "outcome"], page: "public-money/votes"),
        "contract-minutes-check": .init(.accountability, "checklist", title: ["headline"], subtitle: ["board", "date"], detail: "checked_note",
                                        amount: ["amount"], date: ["date"], badge: "status", filters: ["gov_id", "year", "status"], page: "public-money/contracts"),
        "award-follow-up": .init(.accountability, "doc.text.magnifyingglass", title: ["headline"], subtitle: ["company", "award_date"], detail: "later_kinds",
                                 amount: ["amount"], date: ["award_date"], badge: "status", filters: ["gov_id", "year", "status"], page: "public-money/contracts"),
        "member-votes": .init(.accountability, "person.crop.square", title: ["headline"], subtitle: ["member", "date"],
                              date: ["date"], badge: "vote", filters: ["board", "member", "vote"], page: "public-money/votes"),
        "vendor-payments": .init(.accountability, "dollarsign.circle", title: ["vendor"], subtitle: ["government", "payments"],
                                 amount: ["total"], filters: ["government"], page: "public-money/tourist-tax"),
        "debt": .init(.accountability, "creditcard", title: ["government"], subtitle: ["fy"], detail: "total_debt_note",
                      amount: ["total_debt"], page: "compare"),
        "bonds": .init(.accountability, "banknote", title: ["series"], subtitle: ["issuer", "dated_date"], detail: "purpose",
                       amount: ["outstanding", "par_amount"], date: ["dated_date"], badge: "type", filters: ["gov", "type", "status"],
                       page: "compare"),
        "audit-findings": .init(.accountability, "magnifyingglass", title: ["finding"], subtitle: ["government", "fy"],
                                detail: "plain_english", date: ["date_end"], badge: "repeat", filters: ["government", "fy", "repeat"],
                                page: "governments"),
        // People and pay
        "officials-pay": .init(.peopleAndPay, "person.text.rectangle", title: ["name", "title"], subtitle: ["title", "government"],
                               amount: ["annual"], filters: ["government"], page: "people"),
        "salary-leaders": .init(.peopleAndPay, "person.crop.circle.badge.checkmark", title: ["name"], subtitle: ["title", "employer"],
                                amount: ["salary"], date: ["as_of"], filters: ["employer", "department"], page: "people"),
        "board-appointments": .init(.peopleAndPay, "signature", title: ["person"], subtitle: ["board", "government"], detail: "seat",
                                  filters: ["government", "board"], page: "people"),
        "fee-changes": .init(.whatYouPay, "doc.plaintext", title: ["fee"], subtitle: ["government", "effective_date"], detail: "adopted_by",
                                  amount: ["new_amount"], filters: ["government", "category"], page: "public-money/fees-and-bills"),
        "salary-positions": .init(.peopleAndPay, "briefcase", title: ["title"], subtitle: ["employer", "department"],
                                  amount: ["pay_max", "pay_mid", "pay_min"], filters: ["employer", "category", "fiscal_year"],
                                  page: "people"),
        // Elections
        "elections": .init(.elections, "checkmark.seal", title: ["name"], subtitle: ["date", "kind"], date: ["date"], badge: "status", filters: ["kind", "status"], page: "elections/results"),
        "election-results": .init(.elections, "chart.bar", title: ["choice"], subtitle: ["office", "election_name"], date: ["election_date"], badge: "level", filters: ["election_date", "level", "gov_id"], page: "elections/results"),
        "election-dates": .init(.elections, "calendar", title: ["title"], subtitle: ["election", "kind"], date: ["date"], badge: "kind", filters: ["kind"], page: "elections/voting"),
        "voting-locations": .init(.elections, "mappin.and.ellipse", title: ["name"], subtitle: ["address", "city"], detail: "hours", badge: "kind", filters: ["kind", "city"], page: "elections/voting"),
        "public-notices": .init(.more, "megaphone", title: ["title"], subtitle: ["agency", "kind_label"], detail: "text", date: ["published"], badge: "kind_label", filters: ["agency", "kind"], page: "notices"),
        "job-openings": .init(.more, "briefcase", title: ["title"], subtitle: ["employer", "department"], detail: "pay", date: ["posted"], badge: "job_type", filters: ["employer", "job_type"], page: "jobs"),
        "job-boards": .init(.more, "building.2", title: ["employer"], subtitle: ["note"], page: "jobs"),
        "candidates-2026": .init(.elections, "checkmark.seal", title: ["candidate"], subtitle: ["office", "party"],
                                 amount: ["total_raised"], badge: "status", filters: ["office", "government", "status"], page: "elections"),
        "campaign-finance": .init(.elections, "chart.bar", title: ["official"], subtitle: ["office", "election"],
                                  amount: ["total_raised"], filters: ["gov", "election"], page: "connections/campaign-gifts"),
        "campaign-contributions-2026": .init(.elections, "envelope", title: ["contributor"], subtitle: ["candidate", "date"],
                                             amount: ["amount"], date: ["date"], badge: "contributor_type",
                                             filters: ["candidate", "contributor_type"], page: "connections/campaign-gifts"),
        "campaign-history": .init(.elections, "clock.arrow.circlepath", title: ["candidate"], subtitle: ["office", "election_year"],
                                  amount: ["total_raised"], date: ["election_date"], badge: "outcome",
                                  filters: ["election_year", "government", "outcome"], page: "elections/past"),
        "campaign-contributions-history": .init(.elections, "envelope", title: ["contributor"], subtitle: ["candidate", "date"],
                                                amount: ["amount"], date: ["date"], badge: "contributor_type",
                                                filters: ["election_year", "candidate", "contributor_type"], page: "elections/past"),
        "donor-contracts": .init(.elections, "link", title: ["vendor", "contributor"], subtitle: ["candidate", "contract_government"],
                                 amount: ["contribution_amount"], badge: "match_confidence",
                                 filters: ["candidate", "contract_government", "match_confidence"], page: "connections/campaign-gifts"),
        "business-donor-sunbiz": .init(.elections, "building.2", title: ["contributor"], subtitle: ["candidate", "sunbiz_entity_name"],
                                       detail: "sunbiz_doc_number", amount: ["contribution_amount"], date: ["last_date"], badge: "match_method",
                                       filters: ["candidate", "sunbiz_status", "match_method"], page: "connections/campaign-gifts"),
        "shared-owner-groups": .init(.elections, "person.2", title: ["business"], subtitle: ["candidate", "office"],
                                     detail: "business_dates", badge: "business_status", filters: ["candidate"], page: "connections/shared-owners"),
        "over-limit-gifts": .init(.elections, "exclamationmark.triangle", title: ["contributor"], subtitle: ["candidate", "election"],
                                  detail: "gift_list", badge: "status", filters: ["candidate", "status"], page: "connections/shared-owners"),
        // Where the records overlap
        "vote-mentions": .init(.accountability, "text.magnifyingglass", title: ["entity_name"], subtitle: ["board", "date"], detail: "headline", amount: ["amount"], date: ["date"], badge: "outcome", filters: ["board", "entity_kind", "outcome"], page: "public-money/votes"),
        "donor-votes": .init(.accountability, "link", title: ["member"], subtitle: ["company", "date"], detail: "headline", amount: ["gift_amount"], date: ["date"], badge: "member_vote", filters: ["board", "member", "gift_timing"], page: "public-money/votes"),
        "agenda-parties": .init(.accountability, "list.bullet.rectangle", title: ["entity_name", "party"], subtitle: ["board", "meeting_date"], detail: "title", amount: ["amount"], date: ["meeting_date"], badge: "kind", filters: ["board", "kind"], page: "meetings"),
        "development-companies": .init(.accountability, "building.2", title: ["project"], subtitle: ["company", "status"], detail: "description", date: ["approved_date", "applied_date"], badge: "status", filters: ["status"], page: "development"),
        "bid-trail": .init(.accountability, "doc.text.magnifyingglass", title: ["notice_title"], subtitle: ["agency", "stage", "date"], detail: "what", date: ["date"], badge: "stage", filters: ["agency", "stage"], page: "notices"),
        "shared-owner-vendors": .init(.accountability, "person.2", title: ["company"], subtitle: ["officer"], detail: "match", amount: ["paid_by_this_government"], filters: ["officer"], page: "connections/shared-owners"),
        "chamber-overlaps": .init(.accountability, "storefront", title: ["person"], subtitle: ["chamber", "organization"], detail: "title", amount: ["organization_paid_by_governments"], badge: "role_group", filters: ["chamber", "role_group"], page: "chambers"),
        "emergency-purchase-donors": .init(.accountability, "exclamationmark.triangle", title: ["vendor"], subtitle: ["government", "date"], detail: "purpose", amount: ["amount"], date: ["date"], filters: ["government"], page: "public-money/contracts"),
        "campaign-results": .init(.elections, "chart.bar", title: ["candidate"], subtitle: ["office", "election_date"], detail: "election", amount: ["total_raised"], date: ["election_date"], badge: "outcome", filters: ["office", "outcome"], page: "elections/past"),
        "volunteer-needs": .init(.accountability, "hand.raised", title: ["title"], subtitle: ["organization", "city"], detail: "description",
                                 date: ["starts"], badge: "cause", filters: ["cause", "board", "city"], page: "volunteer"),
        "volunteer-orgs": .init(.accountability, "heart.text.square", title: ["name"], subtitle: ["cause", "city"], detail: "mission",
                                amount: ["revenue"], badge: "cause", filters: ["cause", "city"], page: "volunteer"),
        "military-installations": .init(.accountability, "shield", title: ["name"], subtitle: ["branch", "host_unit"], detail: "mission",
                                        badge: "branch", page: "military"),
        "military-news": .init(.accountability, "newspaper", title: ["title"], subtitle: ["installation", "unit"], detail: "summary",
                               date: ["published"], badge: "installation", filters: ["installation", "unit"], page: "military"),
        "federal-contracts": .init(.accountability, "doc.text", title: ["recipient"], subtitle: ["sub_agency", "recipient_city"], detail: "description",
                                   amount: ["obligated"], date: ["last_action_date"], badge: "agency", filters: ["agency", "sub_agency", "recipient_city"], page: "military"),
        "federal-contract-years": .init(.accountability, "chart.bar", title: ["recipient"], subtitle: ["sub_agency"],
                                        amount: ["obligated"], badge: "year", filters: ["year", "agency", "sub_agency"], page: "military"),
        "safety-agencies": .init(.accountability, "shield.lefthalf.filled", title: ["agency"], subtitle: ["government", "service"], detail: "arrangement",
                                 amount: ["budget_amount"], badge: "service", filters: ["government", "service"], page: "public-safety"),
        "crime-counts": .init(.accountability, "chart.bar", title: ["agency"], subtitle: ["offense", "year"], detail: "reporting",
                              badge: "year", filters: ["agency", "offense", "year"], page: "public-safety"),
        "crime-monthly": .init(.accountability, "calendar", title: ["agency"], subtitle: ["offense", "period"],
                               badge: "period", filters: ["agency", "offense", "year"], page: "public-safety"),
        "police-staffing": .init(.accountability, "person.3", title: ["agency"], subtitle: ["year"],
                                 badge: "year", filters: ["agency", "year"], page: "public-safety"),
        "chambers": .init(.accountability, "storefront", title: ["name"], subtitle: ["serves"], detail: "about",
                          amount: ["revenue"], badge: "tax_status", page: "chambers"),
        "chamber-leaders": .init(.accountability, "person.3", title: ["person_name"], subtitle: ["chamber", "title", "organization"],
                                 badge: "role_group", filters: ["chamber", "role_group"], page: "chambers"),
        "planning-boards": .init(.peopleAndPay, "map", title: ["name"], subtitle: ["appointed_by", "next_meeting"], detail: "what_it_does",
                                 date: ["next_meeting", "last_meeting"], badge: "kind", filters: ["gov_id", "kind"], page: "governments"),
        "planning-board-members": .init(.peopleAndPay, "person.3", title: ["name"], subtitle: ["board", "seat"], detail: "source_title",
                                        date: ["term_end", "as_of"], badge: "role", filters: ["gov_id", "board", "role"], page: "governments"),
        "places-directory": .init(.more, "map", title: ["name"], subtitle: ["scope_path", "state_name"], amount: ["budget_total"],
                                  badge: "tier", filters: ["tier", "state_slug", "status"], page: "fl"),
        "beach-access": .init(.more, "beach.umbrella", title: ["name"], subtitle: ["address", "area"], badge: "area", filters: ["area", "wheelchair_access", "vehicle_access"], page: "beaches"),
        "beach-parking": .init(.more, "parkingsign", title: ["nearest_access"], subtitle: ["parking_type"], badge: "spaces", page: "beaches"),
        "beach-water-sites": .init(.more, "drop", title: ["name"], subtitle: ["latest_date"], badge: "latest_rating", filters: ["latest_rating"], page: "beaches"),
        "beach-water-samples": .init(.more, "testtube.2", title: ["site"], subtitle: ["reported"], date: ["date"], badge: "rating", filters: ["site", "rating"], page: "beaches"),
        "beach-conditions": .init(.more, "flag", title: ["period", "flag_color"], subtitle: ["rip_current_risk", "surf_height", "meaning"], detail: "summary",
                                  badge: "kind", filters: ["kind"], page: "beaches"),
        "parks": .init(.more, "tree", title: ["name"], subtitle: ["run_by", "address"], detail: "facilities", badge: "kind", filters: ["run_by", "kind"], page: "parks"),
        "boat-ramps": .init(.more, "sailboat", title: ["name"], subtitle: ["waterbody", "run_by"], badge: "water", filters: ["run_by", "water"], page: "parks"),
        "trails": .init(.more, "figure.hiking", title: ["name"], subtitle: ["area", "surface"], badge: "skill_level", filters: ["area"], page: "parks"),
        "recreation-departments": .init(.more, "figure.run", title: ["name"], subtitle: ["run_by"], page: "parks"),
        "chamber-events": .init(.accountability, "calendar", title: ["title"], subtitle: ["chamber", "venue", "schedule"], detail: "about",
                                date: ["starts"], badge: "category", filters: ["chamber", "kind", "category"], page: "chambers"),
        "community-events": .init(.more, "calendar", title: ["title"], subtitle: ["town", "venue", "source"],
                                  date: ["starts"], badge: "category", filters: ["town", "category", "source"], page: "events"),
        "event-road-closures": .init(.more, "car", title: ["road"], subtitle: ["limits", "event_name"], detail: "source",
                                     date: ["starts_at"], badge: "kind", filters: ["event_name", "kind"], page: "events/ironman-florida"),
        "event-guide": .init(.more, "flag.checkered", title: ["title"], subtitle: ["section", "when_text", "event_name"], detail: "text",
                             badge: "section", filters: ["event_name", "section"], page: "events/ironman-florida"),
        "schools": .init(.more, "graduationcap", title: ["name"], subtitle: ["level", "grades", "city"], amount: ["enrollment"],
                         badge: "latest_grade", filters: ["status", "level", "charter", "city"], page: "schools"),
        "school-grades": .init(.more, "star", title: ["school"], subtitle: ["year"], badge: "grade", filters: ["year", "grade", "school"], page: "schools"),
        "school-grade-state": .init(.more, "star", title: ["school_type"], subtitle: ["school_year"], amount: ["schools_graded"],
                                    filters: ["school_year", "school_type"], page: "schools"),
        "school-bell-times": .init(.more, "clock", title: ["school", "part"], subtitle: ["part", "school_year"], detail: "note", badge: "kind",
                                   filters: ["kind", "group_name"], page: "schools"),
        "school-spending": .init(.more, "dollarsign.circle", title: ["school"], subtitle: ["year"], amount: ["total_per_student"],
                                 filters: ["year", "school"], page: "schools"),
        "school-enrollment": .init(.more, "person.3", title: ["school"], subtitle: ["school_year"], amount: ["enrollment"],
                                   filters: ["school_year", "school"], page: "schools"),
        "school-calendar": .init(.more, "calendar", title: ["title"], subtitle: ["venue"], date: ["starts"], badge: "kind",
                                 filters: ["kind", "school_year"], page: "schools"),
        "school-zones": .init(.more, "map", title: ["zone_name"], subtitle: ["level", "school"], amount: ["area_sq_mi"],
                              filters: ["level"], page: "schools"),
        "restaurants": .init(.accountability, "fork.knife", title: ["business_name"], subtitle: ["kind", "city", "licensee"], detail: "last_result",
                             date: ["last_inspection"], badge: "last_result_level", filters: ["city", "kind", "last_result_level", "licensed_now"], page: "restaurants"),
        "restaurant-inspections": .init(.accountability, "checklist", title: ["business_name"], subtitle: ["city", "inspection_type"], detail: "violation_items",
                                        date: ["date"], badge: "result", filters: ["result_level", "inspection_type", "city"], page: "restaurants"),
        "restaurant-weeks": .init(.accountability, "calendar", title: ["week_start"], subtitle: ["inspections", "follow_ups", "closures"], detail: "routine_met",
                                  date: ["week_end"], page: "restaurants"),
        "restaurant-problems": .init(.accountability, "chart.bar", title: ["violation"], subtitle: ["inspections_cited", "first_visits"], detail: "share",
                                     date: ["period_end"], filters: ["fire_safety"], page: "restaurants"),
        "new-businesses": .init(.accountability, "storefront", title: ["name"], subtitle: ["filing_type", "city"], detail: "restaurants",
                                date: ["filed_date"], badge: "status", filters: ["city", "filing_type", "status", "filed_month"], page: "new-businesses"),
        "weekly-roundup": .init(.more, "envelope", title: ["title"], subtitle: ["government", "town", "venue"], detail: "summary",
                                amount: ["amount"], date: ["starts", "date"], badge: "section", filters: ["section", "government"], page: "this-week"),
        "nonprofits": .init(.accountability, "heart.text.square", title: ["name"], subtitle: ["kind", "city"], detail: "subsection",
                            amount: ["total_revenue", "irs_revenue"], badge: "latest_return_form", filters: ["kind", "city", "subsection"], page: "connections/nonprofits"),
        "nonprofit-board-members": .init(.accountability, "person.3", title: ["person"], subtitle: ["nonprofit", "titles"], detail: "sources",
                                         badge: "role", filters: ["nonprofit", "role"], page: "connections/nonprofits"),
        "nonprofit-board-businesses": .init(.accountability, "building.2", title: ["business"], subtitle: ["person", "match"], amount: ["campaign_gifts_total"],
                                            badge: "business_status", filters: ["person", "business_status"], page: "connections/nonprofits"),
        "nonprofit-payments": .init(.accountability, "banknote", title: ["nonprofit"], subtitle: ["payer", "what"], amount: ["amount"],
                                    badge: "record_type", filters: ["payer", "record_type"], page: "connections/nonprofits"),
        "nonprofit-grants": .init(.accountability, "gift", title: ["recipient"], subtitle: ["grantor", "purpose"], amount: ["cash"],
                                  filters: ["grantor", "tax_year"], page: "connections/nonprofits"),
        "charity-registrations": .init(.accountability, "checkmark.seal", title: ["name"], subtitle: ["status", "city"], detail: "fiscal_year_end",
                                       amount: ["total_revenue"], badge: "status", filters: ["status", "city"], page: "connections/nonprofits"),
        "nonprofit-officials": .init(.accountability, "person.crop.square", title: ["official"], subtitle: ["nonprofit", "titles"],
                                     badge: "sources", filters: ["official", "nonprofit"], page: "connections/nonprofits"),
        "business-officers": .init(.elections, "person.text.rectangle", title: ["officer"], subtitle: ["title", "business"],
                                   detail: "sunbiz_doc_number", badge: "business_status", filters: ["business_status", "officer_kind"], page: "connections/business-ties"),
        "official-businesses": .init(.elections, "briefcase", title: ["business"], subtitle: ["official", "official_role"],
                                     detail: "titles", badge: "business_status", filters: ["official"], page: "connections/business-ties"),
        "official-business-links": .init(.elections, "link", title: ["detail"], subtitle: ["official"],
                                         detail: "link_type", badge: "link_type", filters: ["official", "link_type"], page: "connections/business-ties"),
        "money-map-gifts": .init(.elections, "gift", title: ["donor"], subtitle: ["official", "office"], amount: ["amount"],
                                 badge: "donor_type", filters: ["official", "donor_type", "donor_holds_contracts_here"], page: "connections"),
        "money-map-contracts": .init(.elections, "doc.text", title: ["donor"], subtitle: ["government"],
                                     amount: ["awarded_total", "paid_total"], filters: ["government", "likely_match_only"], page: "connections"),
        "money-map-votes": .init(.elections, "hand.raised", title: ["item"], subtitle: ["official", "vote_date"], detail: "donor",
                                 amount: ["amount"], date: ["vote_date"], badge: "vote", filters: ["official", "vote", "gift_before_or_after_vote"],
                                 page: "connections"),
        // Connections (every government's payees, links and business gifts to officials)
        "connections-payees": .init(.whereItGoes, "point.3.connected.trianglepath.dotted", title: ["name"], subtitle: ["kind", "records"],
                                    amount: ["dollars_in_records"], badge: "kind", filters: ["kind", "gave_to_campaigns"], page: "connections"),
        "connections-payments": .init(.whereItGoes, "arrow.right", title: ["payee"], subtitle: ["payer", "record_type"], detail: "what",
                                      amount: ["amount"], badge: "record_type", filters: ["payer", "record_type"], page: "connections"),
        "connections-links": .init(.whereItGoes, "arrow.left.arrow.right", title: ["name_a"], subtitle: ["name_b"], detail: "connection",
                                   page: "connections"),
        "connections-gifts": .init(.elections, "gift", title: ["donor"], subtitle: ["official", "office"], amount: ["amount"],
                                   badge: "donor_type", filters: ["official", "donor_type", "candidate_2026"], page: "connections"),
        "owner-gifts": .init(.elections, "person.text.rectangle", title: ["donor"], subtitle: ["candidate", "businesses"], amount: ["amount"],
                             date: ["last_date"], filters: ["candidate", "office"], page: "connections/campaign-gifts"),
        // Entity profiles (every person, company, nonprofit and government, and how they connect)
        // Emergencies and hurricane prep
        "evacuation-zones": .init(.more, "map", title: ["zone"], subtitle: ["where_it_is"], detail: "when_ordered", page: "emergency"),
        "emergency-shelters": .init(.more, "house.lodge", title: ["name"], subtitle: ["address", "group_name"], detail: "note", badge: "status", filters: ["shelter_type", "status", "evacuation_zone"], page: "emergency"),
        "emergency-resources": .init(.more, "phone", title: ["name"], subtitle: ["group", "phone"], detail: "about", filters: ["group"], page: "emergency"),
        "emergency-notices": .init(.more, "exclamationmark.triangle", title: ["title"], subtitle: ["source", "kind"], detail: "summary", date: ["issued", "first_seen"], badge: "status", filters: ["kind", "source", "status"], page: "emergency"),
        "hurricane-prep": .init(.more, "checklist", title: ["step"], subtitle: ["topic", "source"], detail: "text", filters: ["topic"], page: "hurricane-prep"),
        "disaster-declarations": .init(.more, "hurricane", title: ["title"], subtitle: ["kind", "incident_type"], date: ["declared"], badge: "kind", filters: ["kind", "incident_type"], page: "hurricane-prep"),
        "rebuild-money": .init(.more, "house.and.flag", title: ["area_name", "zip"], subtitle: ["zip", "program", "event"], amount: ["amount_paid"], date: ["year"], badge: "program", filters: ["program", "event", "zip", "year"], page: "hurricane-prep"),
        "entity-profiles": .init(.more, "person.crop.circle", title: ["name"], subtitle: ["kind_label", "subtitle"],
                                 amount: ["amount_received", "amount_given"], badge: "kind_label", filters: ["kind_label"], page: "people"),
        "entity-connections": .init(.more, "point.3.connected.trianglepath.dotted", title: ["from_name"], subtitle: ["relation_label", "to_name"],
                                    detail: "detail", amount: ["amount"], date: ["last_date"], badge: "relation",
                                    filters: ["relation", "from_kind", "to_kind"], page: "connections"),
        // Reference
        "homestead-exemption-schedule": .init(.whatYouPay, "house", title: ["bills_mailed"], subtitle: ["rules", "fiscal_year"], detail: "note",
                                              amount: ["non_school_exempt"], filters: ["rules"], page: "public-money/amendment-3"),
        "amendment-3-budget-impact": .init(.whatYouPay, "chart.bar.xaxis", title: ["government"], subtitle: ["fiscal_year"], amount: ["revenue_change"],
                                           filters: ["government", "fiscal_year"], page: "public-money/amendment-3"),
        "amendment-3-timeline": .init(.whatYouPay, "calendar", title: ["event"], subtitle: ["when"], detail: "detail", date: ["date"], badge: "status",
                                      filters: ["status"], page: "public-money/amendment-3"),
        "tax-districts": .init(.whatYouPay, "map", title: ["label"], subtitle: ["district"], amount: ["total_millage"],
                               page: "public-money/tax-dollars"),
        "vendors-directory": .init(.more, "building.2", title: ["name"], subtitle: ["vendor_type"], filters: ["vendor_type"],
                                   page: "public-money/vendors"),
        "people-directory": .init(.peopleAndPay, "person.3", title: ["name"], subtitle: ["district"], page: "people"),
        // who held each elected seat since 2016 (the site's first year); a row with no name is a vacancy or a stretch nobody could confirm, so it falls back to the seat
        "officeholder-terms": .init(.peopleAndPay, "person.badge.clock", title: ["person_name", "seat"], subtitle: ["government", "seat"], detail: "note",
                                    date: ["date_start", "date_end"], badge: "how", filters: ["government", "seat", "how"], page: "people"),
        // official headshots its government publishes, one row per person (the photo shows on People rows and person screens)
        "official-photos": .init(.peopleAndPay, "person.3", title: ["name"], subtitle: ["credit"], detail: "source_url", date: ["fetched_on"], page: "people"),
        "person-photos": .init(.peopleAndPay, "person.crop.circle", title: ["name"], subtitle: ["credit"], detail: "source_url", date: ["fetched_on"],
                               filters: ["published_by"], page: "people"),
        // photos of places on the site's own pages (homepage hero, section cards, this-week story, money band), with credit and license
        "site-photos": .init(.more, "photo", title: ["title"], subtitle: ["place_name", "credit"], detail: "source_url", date: ["fetched_on"],
                             badge: "license", filters: ["slot", "license"]),
        "glossary-terms": .init(.more, "book", title: ["term"], subtitle: ["group_name"], detail: "simple", filters: ["group_name"],
                                page: "glossary"),
        "site-updates": .init(.more, "sparkles", title: ["title"], subtitle: ["date"], detail: "text", date: ["date"], page: "updates"),
        "site-menu": .init(.more, "list.bullet", title: ["label"], subtitle: ["section", "lang"], detail: "description",
                           filters: ["section", "lang"]),
        "data-sources": .init(.more, "doc.text.magnifyingglass", title: ["source_name"], subtitle: ["government", "topic"], detail: "what_we_take",
                              badge: "method", filters: ["topic", "government", "method"], page: "data-sources"),
        "data-freshness": .init(.more, "clock", title: ["figure"], subtitle: ["topic", "latest_period"], detail: "next_due",
                                badge: "status", filters: ["topic", "status"], page: "data-sources"),
        "data-source-sites": .init(.more, "globe", title: ["website"], subtitle: ["topic"], detail: "topic",
                                   filters: ["topic"], page: "data-sources"),
        // how much of each government's records since 2016 are on file, per portion (budgets, audits, ...); status is complete / partial / missing
        "data-completeness": .init(.more, "checklist", title: ["portion"], subtitle: ["government", "period"], detail: "missing",
                                   badge: "status", filters: ["government", "portion", "status"], page: "governments"),
    ]

    /// Datasets the app shows in their own tabs rather than in Explore.
    public static let ownScreens: Set<String> = ["government-profiles", "meetings"]

    public static func `for`(_ id: String) -> DatasetSpec {
        known[id] ?? .init(.more, "tablecells", title: ["name", "title", "headline", "government", "vendor"],
                           subtitle: ["government", "date", "fy"], amount: ["amount", "total"], date: ["date"], page: "open-data")
    }

    /// Identifier and housekeeping columns that aren't useful to read.
    public static let hiddenColumns: Set<String> = [
        "gov_id", "vendor_id", "vendor_ids", "person_id", "record_id", "vote_ids", "vote_id", "contract_ids",
        "vote_match_method", "contract_match_method", "schedule_match_method", "date_start", "date_end", "date_precision",
        "lat", "lng", "authority_id", "employer_id", "race_id", "service_id", "members", "page", "id",
        "created_at", "updated_at", "fte_only",
    ]

    // MARK: - Reading a row

    /// The row's title. Organization names that filings write in ALL CAPS read in normal case.
    public func title(_ row: Row) -> String {
        guard let key = titleKeys.first(where: { row.string($0) != nil }), let t = row.string(key) else { return "Record" }
        return isOrgColumn(key) ? Format.orgName(t) : t
    }

    /// Columns holding an organization's name (and `name` in the nonprofit lists).
    func isOrgColumn(_ key: String) -> Bool {
        RecordProfile.orgColumns.contains(key) || (key == "name" && page == "connections/nonprofits")
    }

    public func subtitle(_ row: Row) -> String {
        subtitleKeys.filter { !titleKeys.prefix(1).contains($0) }
            .compactMap { key -> String? in
                guard let v = row[key], !v.isEmpty else { return nil }
                let s = Format.value(v, column: key)
                return isOrgColumn(key) ? Format.orgName(s) : s
            }
            .joined(separator: " · ")
    }

    public func detail(_ row: Row) -> String? { detailKey.flatMap { row.string($0) } }
    public func amount(_ row: Row) -> Double? { row.firstNumber(amountKeys) }
    public func amountKey(_ row: Row) -> String? { amountKeys.first { row.number($0) != nil } }
    public func badge(_ row: Row) -> String? {
        guard let key = badgeKey, let v = row[key], !v.isEmpty else { return nil }
        return Format.value(v, column: key)
    }

    /// A sortable date or year string (ISO dates and "FY2024"-style years both sort correctly as text).
    public func sortDate(_ row: Row) -> String? { row.first(dateKeys) }

    public static func sourceURL(_ row: Row) -> URL? {
        for key in ["source_url", "report_url", "finance_report_url", "official_statement_url", "detail_url", "agenda_url"] {
            if let u = row.url(key) { return u }
        }
        if let first = row.strings("sources").first(where: { $0.hasPrefix("http") }) { return URL(string: first) }
        return nil
    }

    /// Every readable field, labelled and formatted, in catalog order.
    public static func fields(_ row: Row, columns: [DatasetInfo.Column]) -> [(label: String, value: String)] {
        let names = columns.isEmpty ? row.values.keys.sorted() : columns.map(\.name)
        return names.compactMap { name in
            guard !hiddenColumns.contains(name), !name.hasSuffix("_url"), let v = row[name], !v.isEmpty else { return nil }
            return (Format.label(name), Format.value(v, column: name))
        }
    }
}
