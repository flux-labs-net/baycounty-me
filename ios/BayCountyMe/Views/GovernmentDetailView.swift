import SwiftUI
import BayCountyKit

/// One government: the year, at a glance, then one row per part with records (who's in charge, the money, how it
/// compares, meetings, debt, audit findings, savings ideas, its redevelopment agency, every record). Each row opens
/// that part on its own screen for the same year (`part`), so the screen stays short (GovPart).
/// One fiscal-year picker at the top drives every year-based section, as the Year picker does on the site:
/// a year with no record says so and names the nearest years we have (GovYear).
struct GovernmentDetailView: View {
    @Environment(AppStore.self) private var store
    let govID: String
    /// One part on its own screen; nil for the government's main screen.
    var part: GovPart? = nil
    /// The year the main screen had picked when a part was opened.
    var startYear: Int? = nil
    @State private var year: Int?
    @State private var allFindings = false
    @State private var allBonds = false
    @State private var allRecords = false
    @State private var allGlance = false

    /// Datasets this screen reads, besides the government profiles.
    private static let datasets = ["officeholder-terms", "government-years", "budget-years", "debt", "bonds", "audit-findings", "savings-opportunities", "cra-agencies"] + PlanningBoards.datasets

    /// A city page includes its port; the county page includes the airport district (as on the site).
    private var debtIDs: Set<String> {
        var ids: Set<String> = [govID]
        if govID == "pc" { ids.insert("port") }
        if govID == "county" { ids.insert("airport") }
        return ids
    }

    private func rows(_ id: String) -> [Row] { store.rows[id] ?? [] }

    /// Datasets that have rows for this government (empty ones are left off).
    private var related: [DatasetInfo] {
        store.catalog?.records(for: govID) ?? []
    }

    var body: some View {
        if let g = store.government(govID) {
            PageScroll {
                if part == nil {
                    dossierHeader(g)
                }
                if let part {
                    yearPicker
                    partView(part, g)
                } else {
                    yearPicker
                    glance(g)
                    partsMenu(g)
                }
            }
            .navigationTitle(part.map { "\(g.name): \($0.title)" } ?? g.name)
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .topBarTrailing) {
                    let url = g.pageURL ?? URL(string: "https://baycounty.me/governments/\(g.slug)")
                    ShareMenu(text: RecordShare.page(title: g.name, summary: ["Budget, taxes, debt, votes and who's in charge"],
                                                     path: url?.path ?? "/governments"), url: url)
                }
            }
            .task {
                await store.load(Self.datasets)
                await store.loadPeople()
            }
            .refreshable { for d in Self.datasets { await store.load(d, force: true) } }
        } else {
            ContentUnavailableView("Not found", systemImage: "building.columns")
        }
    }

    // MARK: Dossier Header

    private func dossierHeader(_ g: Government) -> some View {
        let yr = GovYear.row(rows("government-years"), gov: govID, year: picked)
        let fyLabel = "FY\(String(picked))"
        let budgetVal = yr?.number("budget_total") ?? g.budgetTotal
        let millageVal = yr?.number("millage") ?? g.millage
        let debtVal = yr?.number("debt_total") ?? g.debtTotal

        let budgetText = budgetVal.map { Format.compactMoney($0) } ?? "No data"
        let taxText = millageVal.map { "\(String(format: "%.4f", $0)) mills" } ?? "None"
        let debtText = debtVal.map { $0 > 0 ? Format.compactMoney($0) : "None" } ?? "No data"
        let popText = g.population.map { Format.number($0.rounded()) } ?? "No data"

        return VStack(alignment: .leading, spacing: 14) {
            HStack(alignment: .top, spacing: 12) {
                VStack(alignment: .leading, spacing: 4) {
                    Text("/fl/bay/\(g.slug)")
                        .font(.system(size: 11, weight: .semibold, design: .monospaced))
                        .foregroundStyle(Brand.salmon)
                    Text(g.name)
                        .font(.system(size: 26, weight: .bold, design: .serif))
                        .foregroundStyle(.primary)
                    Text((g.population.map { "\(Format.number($0.rounded())) residents · " } ?? "") + "Bay County, FL")
                        .font(.caption)
                        .foregroundStyle(.secondary)
                }
                Spacer(minLength: 8)
                GovBadge(govID: govID)
                    .scaleEffect(1.15)
                    .frame(width: 44, height: 44)
            }

            Rectangle().fill(Brand.navy.opacity(0.75)).frame(height: 1.5)

            VStack(spacing: 0) {
                HStack(spacing: 0) {
                    dossierCell(label: "ADOPTED BUDGET", value: budgetText, note: fyLabel)
                    Rectangle().fill(Brand.hairline).frame(width: 1)
                    dossierCell(label: "TAX RATE", value: taxText, note: "Per $1,000 taxable")
                }
                RowDivider()
                HStack(spacing: 0) {
                    dossierCell(label: "DEBT OWED", value: debtText, note: "Audited total")
                    Rectangle().fill(Brand.hairline).frame(width: 1)
                    dossierCell(label: "RESIDENTS", value: popText, note: "2025 estimate")
                }
            }
            .background(Brand.sunken.opacity(0.55), in: RoundedRectangle(cornerRadius: 10, style: .continuous))
            .overlay {
                RoundedRectangle(cornerRadius: 10, style: .continuous).strokeBorder(Brand.hairline, lineWidth: 1)
            }
        }
        .padding(16)
        .background(Brand.surface, in: RoundedRectangle(cornerRadius: 16, style: .continuous))
        .overlay {
            RoundedRectangle(cornerRadius: 16, style: .continuous)
                .strokeBorder(Brand.navy.opacity(0.7), lineWidth: 1.5)
        }
    }

    private func dossierCell(label: String, value: String, note: String) -> some View {
        VStack(alignment: .leading, spacing: 3) {
            Text(label)
                .font(.system(size: 9.5, weight: .semibold, design: .monospaced))
                .tracking(0.6)
                .foregroundStyle(.secondary)
            Text(value)
                .font(.system(size: 16, weight: .bold))
                .monospacedDigit()
                .foregroundStyle(.primary)
                .lineLimit(1)
                .minimumScaleFactor(0.8)
            Text(note)
                .font(.caption2)
                .foregroundStyle(.secondary)
                .lineLimit(1)
        }
        .padding(.horizontal, 12)
        .padding(.vertical, 10)
        .frame(maxWidth: .infinity, alignment: .leading)
    }

    // MARK: Year

    /// The fiscal year every year-based section shows: the one picked, else the current fiscal year.
    private var picked: Int { year ?? startYear ?? Officeholders.fiscalYear(gov: govID) }
    private var short: String { store.government(govID)?.name ?? "this government" }

    private var yearPicker: some View {
        Menu {
            ForEach(GovYear.years(gov: govID), id: \.self) { y in Button("FY\(String(y))") { year = y } }
        } label: {
            HStack(spacing: 6) {
                Image(systemName: "calendar").font(.subheadline)
                Text("Fiscal year \(String(picked))").font(.subheadline.weight(.semibold).monospacedDigit())
                Image(systemName: "chevron.up.chevron.down").font(.caption2)
            }
            .padding(.horizontal, 16)
            .frame(minHeight: 44)
            .card(22)
        }
        .accessibilityLabel("Fiscal year \(String(picked)). Changes every section below.")
        .frame(maxWidth: .infinity, alignment: .leading)
    }

    private func gapNote(_ text: String) -> some View {
        Text(text).font(.footnote).foregroundStyle(.secondary).fixedSize(horizontal: false, vertical: true)
            .padding(12).frame(maxWidth: .infinity, alignment: .leading).card(12)
    }

    // MARK: Parts

    @ViewBuilder private func partView(_ p: GovPart, _ g: Government) -> some View {
        switch p {
        case .who: whosInCharge
        case .money: moneySection(g)
        case .compare: compared(g)
        case .meetings: meetingsSection
        case .planning: planningSection
        case .debt: debtSection
        case .audits: auditSection
        case .savings: savingsSection
        case .cra: craSection
        case .records: recordsSection(g)
        }
    }

    private var upcoming: [Meeting] { Array(Meeting.upcoming(store.meetings).filter { $0.govID == govID }.prefix(3)) }
    private var findingsAll: [Row] { rows("audit-findings").filter { $0.string("gov_id") == govID } }
    private var ideas: [Row] { rows("savings-opportunities").filter { $0.string("gov_id") == govID || $0.strings("gov_ids").contains(govID) } }
    private var cras: [Row] { rows("cra-agencies").filter { $0.string("gov_id") == govID } }

    /// Whether a part has anything to show for this government (any year; a part's own screen says when the year picked has none).
    private func has(_ p: GovPart) -> Bool {
        switch p {
        case .who: !Officeholders.years(rows("officeholder-terms"), gov: govID).isEmpty
        case .money: rows("budget-years").contains { $0.string("gov_id") == govID }
        case .compare: true
        case .meetings: !upcoming.isEmpty
        case .planning: !PlanningBoards.boards(rows("planning-boards"), gov: govID).isEmpty
        case .debt: rows("debt").contains { debtIDs.contains($0.string("gov_id") ?? "") } || rows("bonds").contains { debtIDs.contains($0.string("gov_id") ?? "") }
        case .audits: !findingsAll.isEmpty
        case .savings: !ideas.isEmpty
        case .cra: !cras.isEmpty
        case .records: !related.isEmpty
        }
    }

    /// The one-line answer under each part's name, for the year picked.
    private func summary(_ p: GovPart) -> String {
        let fy = "FY\(String(picked))"
        switch p {
        case .who:
            let n = Officeholders.inOffice(rows("officeholder-terms"), gov: govID, year: picked).count
            return "\(n) seat\(n == 1 ? "" : "s") in \(fy)"
        case .money:
            let b = GovYear.budget(rows("budget-years"), gov: govID, year: picked)
            return b.total.map { "\(Format.compactMoney($0)) \(fy) budget" } ?? "No \(fy) budget on file"
        case .compare: return "Per resident, tax rate and debt beside the others"
        case .meetings: return "\(upcoming.count) on the calendar"
        case .planning: return PlanningBoards.summary(PlanningBoards.boards(rows("planning-boards"), gov: govID))
        case .debt:
            return GovYear.row(rows("government-years"), gov: govID, year: picked)?.number("debt_total").map { "\(Format.compactMoney($0)) owed, end of \(fy)" } ?? "What it owes, bonds and loans"
        case .audits:
            let n = findingsAll.filter { GovYear.fiscalYearOf($0.string("fy")) == picked }.count
            return n > 0 ? "\(n) finding\(n == 1 ? "" : "s") in \(fy)" : "Findings from every audit on file"
        case .savings: return "\(ideas.count) idea\(ideas.count == 1 ? "" : "s") to check"
        case .cra: return cras.compactMap { $0.string("cra") }.joined(separator: ", ")
        case .records: return "\(related.count) datasets with records"
        }
    }

    /// One row per part with records; each opens that part on its own screen for the year picked.
    private func partsMenu(_ g: Government) -> some View {
        let parts = GovPart.shown(has)
        return PageSection(title: "Explore \(g.name)", symbol: "square.grid.2x2", tone: .teal) {
            CardList {
                ForEach(parts) { p in
                    RouteRow(route: .governmentPart(govID, part: p.rawValue, year: picked), title: p.title, detail: summary(p), symbol: p.symbol)
                    if p != parts.last { RowDivider(inset: 50) }
                }
            }
        }
    }

    // MARK: At a glance

    /// The fiscal year's figures (government-years); a figure with no record that year says so, never another year's number.
    private func glance(_ g: Government) -> some View {
        let gy = rows("government-years"), r = GovYear.row(gy, gov: govID, year: picked)
        let fy = "FY\(String(picked))"
        let has = { (c: String) in !GovYear.yearsWith(gy, gov: govID, column: c).isEmpty }
        let findings = rows("audit-findings").filter { $0.string("gov_id") == govID && GovYear.fiscalYearOf($0.string("fy")) == picked }
        var cards: [(String, String, String?)] = []
        if let v = r?.number("budget_total") { cards.append(("Total budget", Format.compactMoney(v), "\(fy) · \(r?.string("budget_status") ?? "adopted")")) }
        else if has("budget_total") { cards.append(("Total budget", "No data", "No \(fy) budget on file")) }
        if let v = r?.number("millage") { cards.append(("Tax rate (mills)", Format.number(v), "Per $1,000 of taxable value")) }
        else if has("millage") { cards.append(("Tax rate (mills)", "No data", "No \(fy) rate on file")) }
        if let v = r?.number("debt_total") { cards.append(("Debt", Format.compactMoney(v), "Audited, end of \(fy)")) }
        else if has("debt_total") { cards.append(("Debt", "No data", "No audited total for \(fy)")) }
        if let v = r?.number("employees_fte") { cards.append(("Employees", Format.number(v), "\(fy) budget, staff positions")) }
        if let v = r?.number("budget_per_resident") { cards.append(("Budget per resident", Format.money(v.rounded()), nil)) }
        if let v = r?.number("general_fund") { cards.append(("General fund", Format.compactMoney(v), nil)) }
        if let v = r?.number("property_tax_levy") { cards.append(("Property tax levied", Format.compactMoney(v), nil)) }
        if !findings.isEmpty { cards.append(("Audit findings", "\(findings.count)", "\(fy) · \(findings.filter { $0.bool("repeat") == true }.count) repeat")) }
        if let v = g.votesRecorded { cards.append(("Votes recorded", "\(v)", (g.splitVotes.map { "\($0) split · " } ?? "") + "all years")) }
        if let v = g.typicalUtilityBill { cards.append(("Typical utility bill", Format.money(v), "Per month, today's rates")) }
        if let v = g.femaMichael { cards.append(("FEMA, Hurricane Michael", Format.compactMoney(v), nil)) }
        return PageSection(title: "At a glance", symbol: "gauge.with.dots.needle.33percent", tone: .blue, caption: "Fiscal year \(String(picked))\(r?.string("period").map { " · " + $0 } ?? "")") {
            // the first four figures; the rest behind "All N figures", so the parts list below stays in reach
            let shown = allGlance ? cards : Array(cards.prefix(4))
            StatGrid {
                ForEach(shown, id: \.0) { c in KPICard(title: c.0, value: c.1, caption: c.2) }
            }
            if cards.count > 4 {
                Button(allGlance ? "Show fewer" : "All \(cards.count) figures") { allGlance.toggle() }
                    .font(.subheadline.weight(.semibold)).frame(maxWidth: .infinity, minHeight: 44)
            }
        }
    }

    // MARK: Who's in charge

    @ViewBuilder private var whosInCharge: some View {
        let terms = rows("officeholder-terms")
        if !Officeholders.years(terms, gov: govID).isEmpty {
            let seats = Officeholders.inOffice(terms, gov: govID, year: picked)
            PageSection(title: "Who's in charge", symbol: "person.3", tone: .teal,
                        caption: "Who held each seat in fiscal year \(String(picked)). Pick another year at the top to see who served then.") {
                CardList {
                    ForEach(seats) { s in
                        seatRow(s)
                        if s.id != seats.last?.id { RowDivider() }
                    }
                }
                NavigationLink(value: Route.people) {
                    Label("Everyone in office and on the ballot", systemImage: "person.3").font(.subheadline.weight(.semibold))
                }
                .foregroundStyle(Brand.navy)
            }
        }
    }

    private func seatRow(_ s: Officeholders.Seat) -> some View {
        VStack(alignment: .leading, spacing: 6) {
            Text(s.seat + (s.appointed ? " (appointed)" : "")).font(.caption.weight(.semibold)).foregroundStyle(.secondary)
            if s.holders.isEmpty {
                Text("No one on record").font(.subheadline).foregroundStyle(.secondary)
            }
            ForEach(s.holders) { h in
                let line = holderLine(h)
                if let pid = h.personID, store.person(pid) != nil {
                    NavigationLink(value: Route.person(pid)) {
                        HStack {
                            holderText(h, line)
                            Spacer(minLength: 4)
                            Image(systemName: "chevron.right").font(.caption.weight(.semibold)).foregroundStyle(.tertiary)
                        }
                        .contentShape(Rectangle())
                    }
                    .buttonStyle(.plain)
                } else {
                    holderText(h, line)
                }
            }
        }
        .padding(.horizontal, 14)
        .padding(.vertical, 11)
        .frame(maxWidth: .infinity, alignment: .leading)
    }

    private func holderText(_ h: Officeholders.Holder, _ line: String) -> some View {
        HStack(spacing: 12) {
            // their official photo (official-photos), or initials, like the site's "Who's in charge" cards
            if !h.vacant && !h.personName.isEmpty {
                PersonInitials(name: h.personName, size: 36, photo: h.personID.flatMap { store.person($0) }?.photoURL)
            }
            VStack(alignment: .leading, spacing: 2) {
                Text(h.vacant ? "Vacant" : h.personName.isEmpty ? "Not confirmed" : h.personName)
                    .font(.subheadline.weight(.semibold))
                    .foregroundStyle(h.vacant || h.personName.isEmpty ? Color.secondary : Color.primary)
                if !line.isEmpty { Text(line).font(.caption).foregroundStyle(.secondary).fixedSize(horizontal: false, vertical: true) }
            }
        }
    }

    private func holderLine(_ h: Officeholders.Holder) -> String {
        var parts: [String] = []
        if h.partOfPeriod {
            let s = h.startDate.map { "from \(Self.short($0))" }, e = h.endDate.map { "until \(Self.short($0))" }
            let range = [s, e].compactMap { $0 }
            parts.append("Part of the year" + (range.isEmpty ? "" : ", " + range.joined(separator: " ")))
        }
        if !h.confirmed { parts.append("Not confirmed from the records found") }
        return parts.joined(separator: " · ")
    }

    /// "2024-11-19" → "Nov 2024".
    static func short(_ d: String) -> String {
        guard let date = Dates.parse(d) else { return d }
        let f = DateFormatter(); f.dateFormat = "MMM yyyy"; f.timeZone = TimeZone(identifier: "America/Chicago")
        return f.string(from: date)
    }

    // MARK: Money

    @ViewBuilder private func moneySection(_ g: Government) -> some View {
        let budgets = rows("budget-years"), fy = "FY\(String(picked))"
        let b = GovYear.budget(budgets, gov: govID, year: picked)
        let bars = { (title: String, caption: String, lines: [GovYear.Line]) in
            CompareBars(title: title, caption: caption, items: lines.prefix(8).map { CompareBars.Item(id: $0.name, label: $0.name, value: $0.amount) },
                        format: Format.compactMoney, labelsAbove: true)
        }
        PageSection(title: "Money in, money out", symbol: "chart.pie", tone: .amber,
                    caption: b.hasAdopted ? "\(fy) \(b.status ?? "adopted") budget" + (b.total.map { " " + Format.compactMoney($0) } ?? "") + (b.generalFund.map { " · general fund " + Format.compactMoney($0) } ?? "") : fy) {
            if !b.hasAdopted {
                gapNote(GovYear.gap("adopted budget", year: picked, have: GovYear.budgetYears(budgets, gov: govID, basis: "adopted", sections: ["total"]), kind: .budget, gov: govID, short: short))
            }
            if !b.revenue.isEmpty { bars("Where the money came from", "Audited, all funds, \(fy)", b.revenue) }
            else { gapNote(GovYear.gap("audited revenue", year: picked, have: GovYear.budgetYears(budgets, gov: govID, basis: "actual", sections: ["revenue"]), kind: .audit, gov: govID, short: short)) }
            if !b.departments.isEmpty { bars("What the general fund pays for", "Adopted \(fy) budget, by department", b.departments) }
            else if !b.spending.isEmpty { bars("What it spent the money on", "Audited, all funds, \(fy), by service", b.spending) }
            if !b.funds.isEmpty { bars("Where the money is budgeted, by fund", "\(fy), largest funds", b.funds) }
            CardList {
                RouteRow(route: .budgetCompare(govID: govID), title: "Compare two budget years", symbol: "arrow.left.arrow.right")
                RowDivider(inset: 50)
                RouteRow(route: .dataset("budget-detail", filters: ["gov_id": govID]), title: "Every budget line", symbol: "list.bullet.rectangle")
                RowDivider(inset: 50)
                RouteRow(route: .taxCalculator(), title: "Your property tax bill", symbol: "percent")
            }
        }
    }

    // MARK: Compared with the others

    private func compared(_ g: Government) -> some View {
        PageSection(title: "Compared with the others", symbol: "chart.bar.xaxis", tone: .blue) {
            VStack(spacing: 12) {
                ForEach([GovMetric.perResident, .millage, .debt], id: \.self) { m in
                    let items = m.items(store.governments)
                    if items.contains(where: { $0.id == govID }) {
                        CompareBars(title: m.title, caption: m.caption, items: items, highlight: govID, format: m.format)
                    }
                }
                if let v = g.votesRecorded, let sv = g.splitVotes, v > 0 {
                    VStack(alignment: .leading, spacing: 8) {
                        Text("Recorded votes").font(.subheadline.weight(.semibold))
                        ShareBar(parts: [.init(label: "Unanimous", value: Double(v - sv), color: Brand.good),
                                         .init(label: "Split", value: Double(sv), color: Brand.amber)])
                    }
                    .padding(14)
                    .frame(maxWidth: .infinity, alignment: .leading)
                    .card(12)
                }
            }
        }
    }

    // MARK: Meetings

    @ViewBuilder private var meetingsSection: some View {
        let upcoming = self.upcoming
        if !upcoming.isEmpty {
            PageSection(title: "Upcoming meetings", symbol: "calendar", tone: .salmon) {
                CardList {
                    ForEach(upcoming) { m in
                        NavigationLink(value: Route.meeting(m.id)) { TodayMeetingRow(meeting: m) }.buttonStyle(.plain)
                        if m.id != upcoming.last?.id { RowDivider(inset: 66) }
                    }
                }
            }
        }
    }

    // MARK: Planning and zoning

    /// Each planning and zoning board: what it decides, its next meeting and who sits on it (site/planning_boards.py).
    @ViewBuilder private var planningSection: some View {
        let boards = PlanningBoards.boards(rows("planning-boards"), gov: govID)
        VStack(alignment: .leading, spacing: 20) {
            ForEach(boards) { b in
                let ms = PlanningBoards.members(rows("planning-board-members"), board: b.string("board_id"))
                PageSection(title: b.string("name") ?? "Planning board", symbol: "map", tone: .teal, caption: b.string("what_it_does")) {
                    CardList {
                        if let next = PlanningBoards.meetingLine(b.string("next_meeting")) {
                            FactRow(label: "Next meeting", value: next, detail: b.string("next_agenda_url") != nil ? "Agenda posted" : "Agenda not posted yet")
                            RowDivider()
                        }
                        if ms.isEmpty {
                            FactRow(label: "Members", value: "Not published online", detail: "Appointed by the \(b.string("appointed_by") ?? "commission")")
                        }
                        ForEach(ms) { m in
                            planningMember(m)
                            if m.id != ms.last?.id { RowDivider() }
                        }
                    }
                    ForEach([b.string("roster_source").map { "Members: \($0)." }, b.string("roster_note"), b.string("records_online")].compactMap { $0 }, id: \.self) { t in
                        Text(t).font(.footnote).foregroundStyle(.secondary).fixedSize(horizontal: false, vertical: true)
                    }
                    WebLink(title: "Next agenda", symbol: "doc.text", url: b.string("next_agenda_url").flatMap(URL.init(string:))).font(.subheadline)
                    WebLink(title: "Board page", url: b.string("page_url").flatMap(URL.init(string:))).font(.subheadline)
                }
            }
        }
    }

    /// A member's row: officials open their profile in the app, everyone else their profile on the site.
    @ViewBuilder private func planningMember(_ m: Row) -> some View {
        let eid = m.string("person_entity_id") ?? ""
        if eid.hasPrefix("person:") {
            NavigationLink(value: Route.person(String(eid.dropFirst(7)))) { FactRow(label: m.string("name") ?? "", value: PlanningBoards.memberLine(m)) }.buttonStyle(.plain)
        } else {
            Button { store.open(BayCountyClient.site.appendingPathComponent(m.string("person_url") ?? "")) } label: {
                FactRow(label: m.string("name") ?? "", value: PlanningBoards.memberLine(m))
            }.buttonStyle(.plain)
        }
    }

    // MARK: Debt

    @ViewBuilder private var debtSection: some View {
        let debt = rows("debt").filter { debtIDs.contains($0.string("gov_id") ?? "") }
        let bonds = rows("bonds").filter { debtIDs.contains($0.string("gov_id") ?? "") }
            .sorted { ($0.number("outstanding") ?? 0) > ($1.number("outstanding") ?? 0) }
        if !debt.isEmpty || !bonds.isEmpty {
            PageSection(title: "Debt", symbol: "creditcard", tone: .salmon,
                        caption: "What it owes, from its latest audit, and every bond, note and loan behind it.") {
                let gy = rows("government-years"), dYears = GovYear.yearsWith(gy, gov: govID, column: "debt_total")
                if let v = GovYear.row(gy, gov: govID, year: picked)?.number("debt_total") {
                    FactRow(label: "End of FY\(String(picked))", value: shortMoney(v), detail: "Audited total for the year picked")
                } else if !dYears.isEmpty {
                    gapNote(GovYear.gap("audited debt total", year: picked, have: dYears, kind: .audit, gov: govID, short: short)
                            + (dYears.last.map { " The details below are from the FY\(String($0)) audit, the latest we have." } ?? ""))
                }
                if !debt.isEmpty {
                    CardList {
                        ForEach(debt) { d in
                            FactRow(label: d.string("government") ?? "Total debt", value: shortMoney(d.number("total_debt")),
                                    detail: d.string("fy"))
                            if d.id != debt.last?.id { RowDivider() }
                        }
                    }
                }
                if !bonds.isEmpty {
                    let shown = allBonds ? bonds : Array(bonds.prefix(5))
                    CardList {
                        ForEach(shown) { b in
                            RecordLinkRow(route: .record("bonds", rowID: b.id), title: b.string("series") ?? b.string("issuer") ?? "Bond",
                                          detail: [b.string("type").map(Format.label), b.string("interest_rate"), b.string("final_maturity").map { "matures \($0)" }]
                                            .compactMap { $0 }.joined(separator: " · "),
                                          value: shortMoney(b.number("outstanding") ?? b.number("par_amount")))
                            if b.id != shown.last?.id { RowDivider() }
                        }
                        if bonds.count > 5 {
                            RowDivider()
                            Button(allBonds ? "Show fewer" : "All \(bonds.count) bonds and loans") { allBonds.toggle() }
                                .font(.subheadline.weight(.semibold)).frame(maxWidth: .infinity, minHeight: 44)
                        }
                    }
                }
            }
        }
    }

    // MARK: Audits

    @ViewBuilder private var auditSection: some View {
        let every = rows("audit-findings").filter { $0.string("gov_id") == govID }
        let findings = every.filter { GovYear.fiscalYearOf($0.string("fy")) == picked }
        if !every.isEmpty {
            let shown = allFindings ? findings : Array(findings.prefix(4))
            PageSection(title: "What the auditors found", symbol: "magnifyingglass", tone: .amber,
                        caption: "Findings from the FY\(String(picked)) audit, in plain English.") {
                if findings.isEmpty {
                    // a year whose audit had no findings still has a report; one we don't have says why
                    gapNote(GovYear.gap("audit findings", year: picked, have: every.compactMap { GovYear.fiscalYearOf($0.string("fy")) }, kind: .audit, gov: govID, short: short))
                }
                if !findings.isEmpty { CardList {
                    ForEach(shown) { f in
                        NavigationLink(value: Route.record("audit-findings", rowID: f.id)) {
                            HStack(alignment: .top, spacing: 8) {
                                VStack(alignment: .leading, spacing: 4) {
                                    HStack(spacing: 6) {
                                        Text(String((f.string("fy") ?? "").prefix(6))).font(.caption.weight(.semibold)).foregroundStyle(.secondary)
                                        if f.bool("repeat") == true { Badge(text: "Repeat", color: Brand.salmon) }
                                    }
                                    Text(f.string("plain_english") ?? f.string("finding") ?? "")
                                        .font(.subheadline).foregroundStyle(.primary).lineLimit(4).multilineTextAlignment(.leading)
                                }
                                Spacer(minLength: 4)
                                Image(systemName: "chevron.right").font(.caption.weight(.semibold)).foregroundStyle(.tertiary)
                            }
                            .padding(.horizontal, 14).padding(.vertical, 11)
                            .contentShape(Rectangle())
                        }
                        .buttonStyle(.plain)
                        if f.id != shown.last?.id { RowDivider() }
                    }
                    if findings.count > 4 {
                        RowDivider()
                        Button(allFindings ? "Show fewer" : "All \(findings.count) findings") { allFindings.toggle() }
                            .font(.subheadline.weight(.semibold)).frame(maxWidth: .infinity, minHeight: 44)
                    }
                } }
            }
        }
    }

    // MARK: Savings

    @ViewBuilder private var savingsSection: some View {
        let ideas = rows("savings-opportunities").filter { $0.string("gov_id") == govID || $0.strings("gov_ids").contains(govID) }
        if !ideas.isEmpty {
            PageSection(title: "Where it could spend less", symbol: "dollarsign.arrow.circlepath", tone: .teal,
                        caption: "Estimates from the public records, with the next step to check each one.") {
                CardList {
                    ForEach(ideas) { i in
                        let low = i.number("savings_low"), high = i.number("savings_high")
                        RecordLinkRow(route: .record("savings-opportunities", rowID: i.id), title: i.string("title") ?? "Savings idea",
                                      detail: [i.string("lever"), i.string("confidence").map { "\($0) confidence" }].compactMap { $0 }.joined(separator: " · "),
                                      value: low.map { l in high.map { "\(Format.compactMoney(l))–\(Format.compactMoney($0))" } ?? Format.compactMoney(l) })
                        if i.id != ideas.last?.id { RowDivider() }
                    }
                }
            }
        }
    }

    // MARK: CRA

    @ViewBuilder private var craSection: some View {
        let cras = rows("cra-agencies").filter { $0.string("gov_id") == govID }
        if !cras.isEmpty {
            PageSection(title: "Redevelopment (CRA)", symbol: "building.2", tone: .blue,
                        caption: "Property tax on growth inside the district goes to the CRA instead of the general budget.") {
                CardList {
                    ForEach(cras) { c in
                        FactRow(label: c.string("cra") ?? "CRA", value: shortMoney(c.number("increment_fy2025")),
                                detail: "Tax increment, FY2025 · base year \(c.string("base_year") ?? "?")")
                        RowDivider()
                    }
                    RouteRow(route: .dataset("cra-payments", filters: ["gov_id": govID]), title: "What it spent the money on", symbol: "list.bullet")
                    RowDivider(inset: 50)
                    RouteRow(route: .craIncrement, title: "Tax increment for every CRA", symbol: "percent")
                }
            }
        }
    }

    // MARK: Records

    private func recordsSection(_ g: Government) -> some View {
        // only datasets with rows for this government; the first few, then the rest behind "All N"
        let shown = allRecords ? related : Array(related.prefix(6))
        return PageSection(title: "Every record", symbol: "tray.full", tone: .blue, caption: "\(related.count) datasets with records for \(g.name).") {
            CardList {
                ForEach(shown) { d in
                    RouteRow(route: .dataset(d.id, filters: ["gov_id": govID]), title: d.title, symbol: DatasetSpec.for(d.id).symbol)
                    if d.id != shown.last?.id { RowDivider(inset: 50) }
                }
                if related.count > 6 {
                    RowDivider()
                    Button(allRecords ? "Show fewer" : "All \(related.count) datasets") { allRecords.toggle() }
                        .font(.subheadline.weight(.semibold)).frame(maxWidth: .infinity, minHeight: 44)
                }
            }
            WebLink(title: "Full profile on BayCounty.me", url: g.pageURL).font(.subheadline)
        }
    }
}
