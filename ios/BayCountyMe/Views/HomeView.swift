import SwiftUI
import BayCountyKit

/// The My Street Home screen (Pocket Civic Almanac + Neighborhood Concierge hybrid):
/// Civic Masthead with interactive place switcher, 3-cell live status strip, Lead Editorial Card,
/// tenure-aware Tax Slice or Utilities card, Concierge quick-action rows, Address dossier & weekend events.
struct HomeView: View {
    @Environment(AppStore.self) private var store
    @Binding var path: [Route]
    @State private var utilities: UtilityLookup?
    @State private var showSetup = false
    @State private var showPlaceSwitcher = false
    /// Live notices from /api/v1/emergency (the archive dataset is a day old); nil until loaded or when offline.
    @State private var liveNotices: [Row]?
    @AppStorage("taxDistrict") private var savedDistrict = ""
    @AppStorage("civicSimpleMode") private var simpleMode = true

    private var today: String { Events.todayKey() }
    private var tenure: HomeTiles.Tenure { store.tenure ?? .unset }

    private var activeTown: String? {
        guard store.home != nil else { return nil }
        return utilities.map { $0.area == "county" ? "Bay County" : $0.areaName } ?? AccountManager.shared.me?.home?.town
    }

    private var placeLabel: String {
        if let t = activeTown, !t.isEmpty { return t }
        return "Bay County"
    }

    var body: some View {
        NavigationStack(path: $path) {
            ScrollView {
                VStack(alignment: .leading, spacing: 16) {
                    CivicMasthead(
                        placeLabel: placeLabel,
                        hasAlerts: !activeNotices.isEmpty,
                        signedIn: AccountManager.shared.signedIn,
                        simpleMode: simpleMode,
                        onToggleMode: { withAnimation(.snappy(duration: 0.18)) { simpleMode.toggle() } },
                        onBrandTap: { path.append(.about) },
                        onPlaceTap: { showPlaceSwitcher = true },
                        onAccountTap: { path.append(.myHome) },
                        onAlertsTap: { path.append(.emergency) }
                    )

                    alertStrip
                    if simpleMode {
                        calmTodayCard
                        tenureLeadCard
                        goingOutGrid
                        calmAskCard
                    } else {
                        statusStrip
                        leadCard
                        tenureLeadCard
                        conciergeRows
                        addressCard
                        weekendSection
                    }

                    VStack(spacing: 6) {
                        FreshnessNote()
                        PoweredByFlux()
                    }
                    .frame(maxWidth: .infinity)
                    .padding(.top, 4)
                }
                .padding(.horizontal, 16)
                .padding(.bottom, 108)
            }
            .background(Brand.canvas)
            .toolbar(.hidden, for: .navigationBar)
            .refreshable { await store.refreshAll() }
            .withRoutes()
            .sheet(isPresented: $showSetup) { HomeSetupView() }
            .sheet(isPresented: $showPlaceSwitcher) {
                PlaceSwitcherSheet(
                    activeTown: activeTown,
                    onEditHome: { showSetup = true },
                    onSelectGov: { govID in path.append(.government(govID)) }
                )
            }
            .onReceive(NotificationCenter.default.publisher(for: .openNotice)) { note in
                guard let url = note.object as? URL else { return }
                if url.path.hasPrefix("/emergency") { store.tab = .home; path = [.emergency] } else { store.open(url) }
            }
            .task {
                await store.loadTax()
                await store.loadAmendment3()
                await store.load([Events.dataset, "beach-conditions", "emergency-notices", "restaurants"])
                await openScreenshotRoute()
                if let r = try? await store.client.get(Emergency.feedPath), let f = try? Emergency.parseFeed(r.data) { liveNotices = f.notices }
            }
            .task(id: store.home?.id) {
                guard let home = store.home else { utilities = nil; return }
                utilities = try? await store.client.utilities(at: home.point)
            }
        }
    }

    // MARK: - Live status strip

    private var allNotices: [Row] { liveNotices ?? store.rows["emergency-notices"] ?? [] }
    private var activeNotices: [Row] { allNotices.filter { $0.string("status") == "active" } }

    private var beachNow: Row? { Outdoors.forecast(store.rows["beach-conditions"] ?? []).first }

    private var beachFlagColor: Color {
        switch beachNow?.string("flag_color") {
        case "Double red", "Red": Brand.salmon
        case "Yellow": Brand.amber
        case "Green": Brand.good
        default: Brand.blue
        }
    }

    private var trashDayText: String {
        guard let raw = utilities?.pickup.first(where: { $0.service == "garbage" })?.days ?? utilities?.pickup.first?.days else {
            return store.home == nil ? "Set addr." : "See schedule"
        }
        return raw.components(separatedBy: ",").first?.trimmingCharacters(in: .whitespaces) ?? raw
    }

    private var statusStrip: some View {
        let flag = beachNow?.string("flag_color") ?? "Check"
        let nAlerts = activeNotices.count
        return HStack(spacing: 1) {
            stripCell(
                title: "BEACHES",
                value: flag,
                dot: beachFlagColor,
                action: { path.append(.beaches) }
            )
            stripCell(
                title: "ALERTS",
                value: nAlerts == 0 ? "0 Active" : "\(nAlerts) Active",
                dot: nAlerts == 0 ? Brand.good : Brand.salmon,
                action: { path.append(.emergency) }
            )
            stripCell(
                title: "TRASH DAY",
                value: trashDayText,
                dot: utilities == nil ? .secondary : Brand.amber,
                action: { path.append(.utilities(store.home)) }
            )
        }
        .background(Brand.hairline)
        .clipShape(RoundedRectangle(cornerRadius: 12, style: .continuous))
        .overlay { RoundedRectangle(cornerRadius: 12, style: .continuous).strokeBorder(Brand.hairline, lineWidth: 1) }
    }

    private func stripCell(title: String, value: String, dot: Color, action: @escaping () -> Void) -> some View {
        Button(action: action) {
            VStack(alignment: .leading, spacing: 3) {
                Text(title)
                    .font(.system(size: 9.5, weight: .semibold, design: .monospaced))
                    .tracking(0.7)
                    .foregroundStyle(.secondary)
                HStack(spacing: 5) {
                    Circle().fill(dot).frame(width: 7, height: 7)
                    Text(value).font(.caption.weight(.bold)).foregroundStyle(.primary).lineLimit(1).minimumScaleFactor(0.8)
                }
            }
            .frame(maxWidth: .infinity, alignment: .leading)
            .padding(.horizontal, 10).padding(.vertical, 9)
            .background(Brand.surface)
        }
        .buttonStyle(.plain)
    }

    // MARK: - Alert strip

    @ViewBuilder private var alertStrip: some View {
        if let a = HomeTiles.alert(allNotices) {
            NavigationLink(value: Route.emergency) {
                HStack(spacing: 12) {
                    Image(systemName: "exclamationmark.triangle.fill").font(.title3).foregroundStyle(Brand.amber)
                    VStack(alignment: .leading, spacing: 2) {
                        Text(a.title).font(.subheadline.weight(.semibold)).foregroundStyle(.primary)
                        Text(a.detail).font(.caption).foregroundStyle(.secondary)
                    }
                    Spacer(minLength: 0)
                    Image(systemName: "chevron.right").font(.caption.weight(.semibold)).foregroundStyle(.secondary)
                }
                .padding(14)
                .background(Brand.amber.opacity(0.16), in: RoundedRectangle(cornerRadius: 14, style: .continuous))
                .contentShape(Rectangle())
            }
            .buttonStyle(.plain)
            .accessibilityIdentifier("alertStrip")
        }
        if let m = AlertArea.firstMapped(allNotices) {
            NavigationLink(value: Route.emergency) {
                VStack(alignment: .leading, spacing: 8) {
                    Text(m.notice.string("title") ?? "").font(.subheadline.weight(.semibold)).foregroundStyle(.primary)
                    if let src = m.notice.string("source") { Text(src).font(.caption).foregroundStyle(.secondary) }
                    AlertMapView(area: m.area, height: 180).allowsHitTesting(false)
                }
                .padding(14).frame(maxWidth: .infinity, alignment: .leading).card(14)
            }
            .buttonStyle(.plain)
            .accessibilityIdentifier("alertMap")
        }
    }

    // MARK: - Lead editorial card

    private var leadCard: some View {
        let now = beachNow
        let flag = now?.string("flag_color")
        let risk = now?.string("rip_current_risk") ?? "Low"
        let surf = now?.string("surf_height") ?? "1 to 2 ft"
        let water = (now?.string("water_temperature") ?? "66 degrees").replacingOccurrences(of: " degrees", with: "°F")
        let nextM = Meeting.upcoming(store.meetings).first
        let restaurantCount = store.catalog?.datasets.first(where: { $0.id == "restaurants" })?.rows ?? 875

        let kicker = store.home.map { "TODAY NEAR \($0.display.uppercased())" } ?? "TODAY IN BAY COUNTY"
        let headline: String = {
            if let a = activeNotices.first {
                let raw = a.string("title") ?? "Active notice in Bay County."
                return raw.count > 68 ? "\(activeNotices.count) active notice\(activeNotices.count == 1 ? "" : "s") in Bay County." : raw
            }
            if flag == "Double red" || flag == "Red" { return "\(flag!) beach flag today." }
            return "Quiet weather & clear water today."
        }()
        let summary: String = {
            var bits: [String] = []
            bits.append("\(risk) rip current risk at the beach")
            if activeNotices.isEmpty { bits.append("zero active local alerts") }
            if let m = nextM, let s = m.start {
                let f = DateFormatter(); f.locale = Locale(identifier: "en_US_POSIX"); f.timeZone = TimeZone(identifier: "America/Chicago"); f.dateFormat = "EEE h:mm a"
                bits.append("\(m.boardName) meets \(f.string(from: s))")
            }
            return bits.joined(separator: ", ") + "."
        }()

        return VStack(alignment: .leading, spacing: 10) {
            HStack {
                Text(kicker)
                    .font(.system(size: 10.5, weight: .semibold, design: .monospaced))
                    .tracking(0.8)
                    .foregroundStyle(Brand.salmon)
                    .lineLimit(1)
                Spacer(minLength: 6)
                CivicPill(text: activeTown ?? "Bay County", tone: Brand.good)
            }

            Text(headline)
                .font(.system(size: 22, weight: .bold, design: .serif))
                .foregroundStyle(.primary)
                .fixedSize(horizontal: false, vertical: true)

            Text(summary)
                .font(.subheadline)
                .foregroundStyle(.secondary)
                .fixedSize(horizontal: false, vertical: true)

            HStack(spacing: 8) {
                NavigationLink(value: Route.beaches) {
                    VStack(alignment: .leading, spacing: 3) {
                        Text("BEACH SURF")
                            .font(.system(size: 9.5, weight: .semibold, design: .monospaced))
                            .foregroundStyle(.secondary)
                        Text(surf).font(.system(size: 16, weight: .bold, design: .serif)).foregroundStyle(.primary).lineLimit(1)
                        Text("\(water) · \(risk) risk").font(.caption).foregroundStyle(.secondary).lineLimit(1)
                    }
                    .frame(maxWidth: .infinity, alignment: .leading)
                    .padding(11)
                    .background(Brand.canvas, in: RoundedRectangle(cornerRadius: 11, style: .continuous))
                    .overlay { RoundedRectangle(cornerRadius: 11, style: .continuous).strokeBorder(Brand.hairline, lineWidth: 1) }
                }
                .buttonStyle(.plain)

                NavigationLink(value: Route.restaurants) {
                    VStack(alignment: .leading, spacing: 3) {
                        Text("DINING INSPECTIONS")
                            .font(.system(size: 9.5, weight: .semibold, design: .monospaced))
                            .foregroundStyle(.secondary)
                        Text("\(Format.number(Double(restaurantCount))) Spots")
                            .font(.system(size: 16, weight: .bold, design: .serif)).foregroundStyle(.primary).lineLimit(1)
                        Text("Updated daily").font(.caption).foregroundStyle(.secondary).lineLimit(1)
                    }
                    .frame(maxWidth: .infinity, alignment: .leading)
                    .padding(11)
                    .background(Brand.canvas, in: RoundedRectangle(cornerRadius: 11, style: .continuous))
                    .overlay { RoundedRectangle(cornerRadius: 11, style: .continuous).strokeBorder(Brand.hairline, lineWidth: 1) }
                }
                .buttonStyle(.plain)
            }
        }
        .padding(16)
        .card(16)
    }

    // MARK: - Calm Mode Cards (Simple View)

    private var calmTodayCard: some View {
        let now = beachNow
        let flag = now?.string("flag_color") ?? "Green"
        let risk = now?.string("rip_current_risk") ?? "Low"
        let water = (now?.string("water_temperature") ?? "66 degrees").replacingOccurrences(of: " degrees", with: "°F")
        let kicker = store.home.map { "1 · TODAY NEAR \($0.display.uppercased())" } ?? "1 · TODAY IN BAY COUNTY"
        let headline: String = {
            if let a = activeNotices.first {
                let raw = a.string("title") ?? "Active notice in Bay County."
                return raw.count > 68 ? "\(activeNotices.count) active notice\(activeNotices.count == 1 ? "" : "s") in Bay County." : raw
            }
            if flag == "Double red" || flag == "Red" { return "\(flag) beach flag today." }
            return "Quiet weather & clear water today."
        }()
        let summary = "\(flag) beach flag · \(risk) rip current risk · \(activeNotices.isEmpty ? "Zero active alerts" : "\(activeNotices.count) active alerts")" +
            (utilities != nil ? " · Next trash \(trashDayText)." : ".")

        return NavigationLink(value: activeNotices.isEmpty ? Route.beaches : Route.emergency) {
            VStack(alignment: .leading, spacing: 10) {
                HStack {
                    Text(kicker)
                        .font(.system(size: 10.5, weight: .semibold, design: .monospaced))
                        .tracking(0.8)
                        .foregroundStyle(Brand.good)
                        .lineLimit(1)
                    Spacer(minLength: 8)
                    CivicIcon(kind: .beach, size: 18)
                }
                Text(headline)
                    .font(.system(size: 21, weight: .bold, design: .serif))
                    .foregroundStyle(.primary)
                    .multilineTextAlignment(.leading)
                    .fixedSize(horizontal: false, vertical: true)
                Text(summary)
                    .font(.subheadline)
                    .foregroundStyle(.secondary)
                    .multilineTextAlignment(.leading)
                    .fixedSize(horizontal: false, vertical: true)
                HStack(spacing: 8) {
                    CivicPill(text: "\(flag) Flag · \(water)", tone: Brand.good)
                    CivicPill(text: activeNotices.isEmpty ? "0 Alerts" : "\(activeNotices.count) Alerts",
                              tone: activeNotices.isEmpty ? .secondary : Brand.salmon)
                }
            }
            .padding(16)
            .frame(maxWidth: .infinity, alignment: .leading)
            .background(Brand.surface, in: RoundedRectangle(cornerRadius: 16, style: .continuous))
            .overlay {
                RoundedRectangle(cornerRadius: 16, style: .continuous)
                    .strokeBorder(Brand.navy.opacity(0.72), lineWidth: 1.5)
            }
        }
        .buttonStyle(PressScale())
    }

    private var goingOutGrid: some View {
        let restaurantCount = store.catalog?.datasets.first(where: { $0.id == "restaurants" })?.rows ?? 1445
        let eventRows = store.rows[Events.dataset] ?? []
        let pickCount = weekendPicks(eventRows, town: AccountManager.shared.me?.home?.town).rows.count
        return HStack(spacing: 10) {
            NavigationLink(value: Route.restaurants) {
                VStack(alignment: .leading, spacing: 8) {
                    CivicIconBadge(kind: .dining, boxSize: 36, iconSize: 20)
                    Text("Restaurants")
                        .font(.subheadline.weight(.bold))
                        .foregroundStyle(.primary)
                    Text("\(Format.number(Double(restaurantCount))) kitchens & scores")
                        .font(.caption)
                        .foregroundStyle(.secondary)
                        .lineLimit(2)
                        .multilineTextAlignment(.leading)
                }
                .padding(14)
                .frame(maxWidth: .infinity, minHeight: 118, alignment: .topLeading)
                .card(15)
            }
            .buttonStyle(PressScale())

            NavigationLink(value: Route.events) {
                VStack(alignment: .leading, spacing: 8) {
                    CivicIconBadge(kind: .events, boxSize: 36, iconSize: 20)
                    Text("This Weekend")
                        .font(.subheadline.weight(.bold))
                        .foregroundStyle(.primary)
                    Text(pickCount > 0 ? "\(pickCount) local events & markets" : "Local festivals & calendars")
                        .font(.caption)
                        .foregroundStyle(.secondary)
                        .lineLimit(2)
                        .multilineTextAlignment(.leading)
                }
                .padding(14)
                .frame(maxWidth: .infinity, minHeight: 118, alignment: .topLeading)
                .card(15)
            }
            .buttonStyle(PressScale())
        }
    }

    private var calmAskCard: some View {
        VStack(alignment: .leading, spacing: 10) {
            Text("4 · NEED SOMETHING ELSE?")
                .font(.system(size: 10.5, weight: .semibold, design: .monospaced))
                .tracking(0.8)
                .foregroundStyle(Brand.salmon)

            Button { store.tab = .search } label: {
                HStack(spacing: 10) {
                    CivicIcon(kind: .search, size: 16)
                    Text("Ask anything about Bay County...")
                        .font(.subheadline)
                        .foregroundStyle(.secondary)
                    Spacer()
                }
                .padding(.horizontal, 13)
                .frame(minHeight: 44)
                .background(Brand.canvas, in: RoundedRectangle(cornerRadius: 12, style: .continuous))
                .overlay {
                    RoundedRectangle(cornerRadius: 12, style: .continuous)
                        .strokeBorder(Brand.navy.opacity(0.75), lineWidth: 1.5)
                }
            }
            .buttonStyle(.plain)

            HStack(spacing: 8) {
                NavigationLink(value: Route.beaches) {
                    HStack(spacing: 6) {
                        CivicIcon(kind: .beach, size: 14)
                        Text("Beach safety")
                            .font(.caption.weight(.semibold))
                            .foregroundStyle(.primary)
                    }
                    .padding(.horizontal, 11).padding(.vertical, 7)
                    .background(Brand.sunken, in: Capsule())
                }
                .buttonStyle(.plain)

                NavigationLink(value: Route.meetings) {
                    HStack(spacing: 6) {
                        CivicIcon(kind: .meetings, size: 14)
                        Text("Next meeting")
                            .font(.caption.weight(.semibold))
                            .foregroundStyle(.primary)
                    }
                    .padding(.horizontal, 11).padding(.vertical, 7)
                    .background(Brand.sunken, in: Capsule())
                }
                .buttonStyle(.plain)
            }
        }
        .padding(15)
        .card(16)
    }

    // MARK: - Tenure-aware Property Tax Slice or Utilities Lead Card

    private var district: TaxModel.District? {
        guard let m = store.taxModel else { return nil }
        return HomeTiles.taxDistrict(model: m, utilities: utilities, saved: savedDistrict)
    }

    @ViewBuilder private var tenureLeadCard: some View {
        if tenure == .rent {
            let n = utilities?.services.count ?? 0
            NavigationLink(value: Route.utilities(store.home)) {
                VStack(alignment: .leading, spacing: 10) {
                    HStack {
                        Text("UTILITIES & TRASH DAY")
                            .font(.system(size: 10.5, weight: .semibold, design: .monospaced))
                            .tracking(0.8)
                            .foregroundStyle(Brand.good)
                        Spacer()
                        CivicPill(text: trashDayText, tone: Brand.good)
                        CivicIcon(kind: .home, size: 18)
                    }
                    Text(utilities?.areaName ?? "Your water, power & pickup schedule")
                        .font(.system(size: 22, weight: .bold, design: .serif))
                        .foregroundStyle(.primary)
                    Text(n > 0 ? "Who provides each of \(n) local services at your address, plus holiday trash dates." : "Look up water, power, gas and garbage providers for any street.")
                        .font(.subheadline).foregroundStyle(.secondary)
                }
                .frame(maxWidth: .infinity, alignment: .leading)
                .padding(16)
                .card(16)
            }
            .buttonStyle(PressScale())
            .accessibilityIdentifier("tile-utilities")
        } else if let m = store.taxModel, let d = district {
            let est = TaxCalculator.estimate(model: m, district: d, value: HomeTiles.sampleValue, homestead: true)
            let L = m.latest
            let gname: (String) -> String = { g in g == "city" ? TaxCalculator.cityName(model: m, district: d) : m.groupName(g) }
            NavigationLink(value: Route.taxBill(districtID: d.id)) {
                VStack(alignment: .leading, spacing: 10) {
                    HStack {
                        Text("YOUR 2026 PROPERTY TAX")
                            .font(.system(size: 10.5, weight: .semibold, design: .monospaced))
                            .tracking(0.8)
                            .foregroundStyle(Brand.salmon)
                        Spacer()
                        CivicPill(text: "\(Format.number(d.total[L])) mills", tone: .secondary)
                        CivicIcon(kind: .tax, size: 18)
                    }
                    HStack(alignment: .firstTextBaseline) {
                        Text(Format.money(est.total))
                            .font(.system(size: 30, weight: .bold, design: .serif))
                            .monospacedDigit()
                            .foregroundStyle(.primary)
                        Spacer(minLength: 8)
                        Text("\(Format.money(est.total / 12))/mo · Homestead on")
                            .font(.caption)
                            .foregroundStyle(.secondary)
                    }
                    StackBar(parts: est.byGroup.map { (gname($0.group), $0.amount, TaxColors.color($0.group)) })
                    HStack(spacing: 12) {
                        ForEach(est.byGroup.prefix(3)) { g in
                            let pct = est.total > 0 ? Int((g.amount / est.total * 100).rounded()) : 0
                            HStack(spacing: 4) {
                                Text("\(pct)%").fontWeight(.bold).foregroundStyle(.primary)
                                Text(gname(g.group)).foregroundStyle(.secondary).lineLimit(1)
                            }
                            .font(.caption)
                        }
                    }
                }
                .frame(maxWidth: .infinity, alignment: .leading)
                .padding(16)
                .card(16)
            }
            .buttonStyle(PressScale())
            .accessibilityIdentifier("tile-tax")
        }
    }

    // MARK: - Concierge Question Rows

    private var conciergeRows: some View {
        let nextM = Meeting.upcoming(store.meetings).first
        let restaurantCount = store.catalog?.datasets.first(where: { $0.id == "restaurants" })?.rows ?? 875
        return VStack(spacing: 10) {
            NavigationLink(value: Route.restaurants) {
                HStack(spacing: 12) {
                    Text("\(restaurantCount)")
                        .font(.system(size: 11.5, weight: .bold, design: .monospaced))
                        .minimumScaleFactor(0.75)
                        .lineLimit(1)
                        .foregroundStyle(Brand.good)
                        .frame(width: 40, height: 40)
                        .background(Brand.good.opacity(0.13), in: RoundedRectangle(cornerRadius: 10, style: .continuous))
                    VStack(alignment: .leading, spacing: 2) {
                        Text("Check a restaurant before you go").font(.subheadline.weight(.semibold)).foregroundStyle(.primary)
                        Text("State health inspections, warnings & closures").font(.caption).foregroundStyle(.secondary)
                    }
                    Spacer(minLength: 4)
                    Image(systemName: "arrow.right").font(.caption.weight(.semibold)).foregroundStyle(.secondary)
                        .frame(width: 28, height: 28).background(Brand.sunken, in: Circle())
                }
                .padding(12)
                .card(14)
            }
            .buttonStyle(.plain)

            NavigationLink(value: nextM.map { Route.meeting($0.id) } ?? Route.meetings) {
                HStack(spacing: 12) {
                    meetingDateBadge(nextM?.start)
                    VStack(alignment: .leading, spacing: 2) {
                        Text(nextM?.boardName ?? "Upcoming public meetings")
                            .font(.subheadline.weight(.semibold)).foregroundStyle(.primary).lineLimit(1)
                        Text(meetingDetail(nextM))
                            .font(.caption).foregroundStyle(.secondary).lineLimit(1)
                    }
                    Spacer(minLength: 4)
                    Image(systemName: "arrow.right").font(.caption.weight(.semibold)).foregroundStyle(.secondary)
                        .frame(width: 28, height: 28).background(Brand.sunken, in: Circle())
                }
                .padding(12)
                .card(14)
            }
            .buttonStyle(.plain)
        }
    }

    private func meetingDateBadge(_ d: Date?) -> some View {
        let day: String = {
            guard let d else { return "MEET" }
            return Self.weekday.string(from: d).uppercased()
        }()
        let num: String = d.map { Self.dayNumber.string(from: $0) } ?? "—"
        return VStack(spacing: 1) {
            Text(day).font(.system(size: 9, weight: .bold, design: .monospaced)).foregroundStyle(Brand.salmon)
            Text(num).font(.system(size: 16, weight: .bold, design: .serif)).foregroundStyle(.primary)
        }
        .frame(width: 40, height: 42)
        .background(Brand.sunken, in: RoundedRectangle(cornerRadius: 10, style: .continuous))
        .overlay { RoundedRectangle(cornerRadius: 10, style: .continuous).strokeBorder(Brand.hairline, lineWidth: 1) }
    }

    private func meetingDetail(_ m: Meeting?) -> String {
        guard let m else { return "When every commission and board meets" }
        let time = m.hasTime ? m.start.map { MeetingRow.time.string(from: $0) } : nil
        let status = m.moneyTotal > 0 ? Format.compactMoney(m.moneyTotal) : "Agenda & minutes"
        return [time, status].compactMap { $0 }.joined(separator: " · ")
    }

    // MARK: - My Address

    private var addressCard: some View {
        CardList {
            if let home = store.home {
                NavigationLink(value: Route.address(home)) {
                    AddressCardRow(symbol: "house.fill", eyebrow: "My Address", title: home.display,
                                   detail: "Tax estimate, representatives, schools, flood zone")
                }
                .buttonStyle(.plain)
                Divider().padding(.leading, 62)
                NavigationLink(value: Route.myAddress) {
                    Label("Look up another address", systemImage: "magnifyingglass")
                        .font(.subheadline.weight(.medium)).foregroundStyle(Brand.navy)
                        .frame(maxWidth: .infinity, alignment: .leading)
                        .padding(.horizontal, 14).padding(.vertical, 12)
                        .contentShape(Rectangle())
                }
                .buttonStyle(.plain)
                Divider().padding(.leading, 14)
                Button { showSetup = true } label: {
                    HStack {
                        Text("Own or rent").font(.subheadline.weight(.medium)).foregroundStyle(.primary)
                        Spacer()
                        Text(store.tenure.map { $0 == .unset ? "Not set" : $0.label } ?? "Not set").font(.subheadline).foregroundStyle(.secondary)
                        Image(systemName: "chevron.right").font(.caption.weight(.semibold)).foregroundStyle(.tertiary)
                    }
                    .padding(.horizontal, 14).padding(.vertical, 12)
                    .contentShape(Rectangle())
                }
                .buttonStyle(.plain)
                .accessibilityIdentifier("tenureRow")
            } else {
                Button { showSetup = true } label: {
                    AddressCardRow(symbol: "mappin.and.ellipse", eyebrow: "My Address", title: "What applies to your address?",
                                   detail: "Trash day, who represents you, schools, flood and evacuation zones")
                }
                .buttonStyle(.plain)
            }
        }
        .accessibilityIdentifier("myAddressCard")
    }

    // MARK: - This weekend

    @ViewBuilder private var weekendSection: some View {
        let all = store.rows[Events.dataset] ?? []
        if !all.isEmpty {
            let w = weekendPicks(all, town: AccountManager.shared.me?.home?.town)
            let picks = w.rows
            VStack(alignment: .leading, spacing: 12) {
                SectionHeader(title: w.title, action: "All events") { path.append(.events) }
                if let note = w.note {
                    Text(note).font(.subheadline).foregroundStyle(.secondary)
                }
                if picks.isEmpty {
                    Text("Nothing listed yet.").font(.subheadline).foregroundStyle(.secondary)
                        .padding(14).frame(maxWidth: .infinity, alignment: .leading).card(14)
                } else {
                    CardList {
                        ForEach(picks) { r in
                            WeekendEventRow(row: r)
                            if r.id != picks.last?.id { RowDivider(inset: 74) }
                        }
                    }
                }
            }
        }
    }

    private func weekendPicks(_ all: [Row], town: String?) -> (title: String, note: String?, rows: [Row]) {
        func pick(_ rows: [Row]) -> (weekend: Bool, rows: [Row]) {
            let w = TodayBrief.weekendEvents(rows, today: today)
            return w.isEmpty ? (false, Array(Events.featured(rows, today: today, until: Events.plusDays(21)).prefix(4))) : (true, w)
        }
        if let town {
            let mine = pick(all.filter { $0.string("town") == town })
            if !mine.rows.isEmpty { return ((mine.weekend ? "This weekend" : "Coming up") + " in \(town)", nil, mine.rows) }
            let rest = pick(all)
            return (rest.weekend ? "This weekend" : "Coming up", "Nothing listed in \(town) yet. Here's the rest of Bay County.", rest.rows)
        }
        let rest = pick(all)
        return (rest.weekend ? "This weekend" : "Coming up", nil, rest.rows)
    }

    static let weekday: DateFormatter = { let f = DateFormatter(); f.timeZone = TimeZone(identifier: "America/Chicago"); f.dateFormat = "EEE"; return f }()
    static let dayNumber: DateFormatter = { let f = DateFormatter(); f.timeZone = TimeZone(identifier: "America/Chicago"); f.dateFormat = "d"; return f }()
    static let month: DateFormatter = { let f = DateFormatter(); f.timeZone = TimeZone(identifier: "America/Chicago"); f.dateFormat = "MMM"; return f }()

    private func openScreenshotRoute() async {
        let args = ProcessInfo.processInfo.arguments
        guard let i = args.firstIndex(of: "-screen"), i + 1 < args.count, path.isEmpty else { return }
        let arg = args[i + 1]
        let simple: [String: Route] = [
            "tax": .taxCalculator(districtID: "Lynn Haven", value: 250_000, homestead: true), "amendment3": .amendment3(districtID: "Panama City", value: 300_000, homestead: true),
            "glossary": .glossary, "vendors": .vendors, "people": .people, "moneymap": .moneyMap, "donors": .donorContracts,
            "updates": .updates, "about": .about, "cra": .cra, "myaddress": .myAddress, "contracts": .dataset("contracts"),
            "vendor": .vendor("roberts-and-roberts"), "person": .person("clair-pease"), "explore": .explore,
            "votes": .dataset("votes"), "salaries": .dataset("salary-positions"),
            "accountability": .accountability, "accproject": .accountabilityProject("pcb-fbr-seg3"),
            "budget": .budgetCompare(govID: "lh"), "craincrement": .craIncrement, "chambers": .chambers, "events": .events, "beaches": .beaches, "parks": .parks, "schools": .schools, "emergency": .emergency, "hurricaneprep": .hurricanePrep, "volunteer": .volunteer, "military": .military, "myhome": .myHome, "myhome:settings": .myHome, "pastelections": .dataset("campaign-history"),
            "roads": .dataset("road-contracts"), "development": .dataset("development-projects"),
            "restaurants": .restaurants, "restaurant": .restaurant("1305433"), "restaurantsabout": .restaurantsAbout, "newbusinesses": .dataset("new-businesses"),
            "publicsafety": .publicSafety, "overlaps": .overlaps, "taxbill": .taxBill(), "recordslibrary": .recordsLibrary,
        ]
        if arg == "setup" { showSetup = true; return }
        if let r = simple[arg] { path = [r]; return }
        // "restaurants:closed" or "restaurants:new" opens the list on that chip
        if ["restaurants:closed", "restaurants:new"].contains(arg) { path = [.restaurants]; return }
        if arg == "tab:search" { store.tab = .search; return }
        if arg == "tab:meetings" { path = [.meetings]; return }
        let tabs: [String: AppStore.Tab] = ["tab:governments": .decides, "tab:decides": .decides, "tab:living": .living, "tab:money": .money]
        if let t = tabs[arg] { store.tab = t; return }
        if arg.hasPrefix("gov:") { path = [.government(String(arg.dropFirst(4)))]; return }
        if arg == "record:contract" || arg == "record:vote" {
            let ds = arg == "record:contract" ? "contracts" : "votes"
            await store.load(ds)
            let rows = store.rows[ds] ?? []
            let pick = ds == "contracts" ? rows.first { $0.string("vendor") == "Ten-8 Fire & Safety, LLC" }
                                         : rows.first { $0.string("headline") == "Approved $62.45 million FY2027 general fund budget" }
            if let r = pick ?? rows.first { path = [.record(ds, rowID: r.id)] }
            return
        }
        if arg == "record:board" || arg == "record:nonprofit" {
            let ds = arg == "record:board" ? "nonprofit-board-members" : "nonprofits"
            await store.load(ds)
            let rows = store.rows[ds] ?? []
            let pick = rows.first { $0.string("nonprofit_id") == "np-sb-n01000008288" && (ds == "nonprofits" || $0.string("person") == "Kathy Bass") }
            if let r = pick ?? rows.first { path = [.record(ds, rowID: r.id)] }
            return
        }
        if arg.hasPrefix("utilities:") {
            let q = String(arg.dropFirst("utilities:".count))
            if let m = try? await store.gis.search(q).matches.first { path = [.utilities(m)] }
            return
        }
        if arg.hasPrefix("address:") {
            let q = String(arg.dropFirst("address:".count))
            if let m = try? await store.gis.search(q).matches.first { path = [.address(m)] }
        }
    }
}

private struct AddressCardRow: View {
    let symbol: String
    let eyebrow: String
    let title: String
    let detail: String

    var body: some View {
        HStack(spacing: 12) {
            Image(systemName: symbol).font(.title3).foregroundStyle(Brand.navy)
                .frame(width: 36, height: 36)
                .background(Brand.navy.opacity(0.1), in: RoundedRectangle(cornerRadius: 10, style: .continuous))
            VStack(alignment: .leading, spacing: 2) {
                Text(eyebrow).font(.caption).foregroundStyle(.secondary)
                Text(title).font(.headline).foregroundStyle(.primary).multilineTextAlignment(.leading)
                Text(detail).font(.caption).foregroundStyle(.secondary).multilineTextAlignment(.leading)
            }
            Spacer(minLength: 0)
            Image(systemName: "chevron.right").font(.caption.weight(.semibold)).foregroundStyle(.tertiary)
        }
        .padding(14)
        .contentShape(Rectangle())
    }
}

/// Preserved component for any secondary views referencing HomeTileView.
struct HomeTileView: View {
    let tile: HomeTiles.Tile
    var wide = false

    private var tone: Color {
        switch tile.tone { case "teal": Brand.good; case "amber": Brand.amber; case "salmon": Brand.salmon; default: Brand.navy }
    }

    var body: some View {
        VStack(alignment: .leading, spacing: 6) {
            Label(tile.eyebrow, systemImage: tile.symbol)
                .font(.caption.weight(.semibold))
                .foregroundStyle(tile.featured ? AnyShapeStyle(Color.white.opacity(0.9)) : AnyShapeStyle(tone))
            Text(tile.value)
                .font(.title2.weight(.semibold)).monospacedDigit()
                .foregroundStyle(tile.featured ? AnyShapeStyle(Color.white) : AnyShapeStyle(HierarchicalShapeStyle.primary))
                .lineLimit(2).minimumScaleFactor(0.8)
            Text(tile.detail)
                .font(.caption)
                .foregroundStyle(tile.featured ? AnyShapeStyle(Color.white.opacity(0.85)) : AnyShapeStyle(HierarchicalShapeStyle.secondary))
                .multilineTextAlignment(.leading)
            Spacer(minLength: 0)
        }
        .frame(maxWidth: .infinity, minHeight: wide ? 0 : 118, alignment: .topLeading)
        .padding(14)
        .background {
            if tile.featured {
                RoundedRectangle(cornerRadius: 16, style: .continuous).fill(Brand.navyFill)
            } else {
                RoundedRectangle(cornerRadius: 16, style: .continuous).fill(Brand.surface)
                    .overlay { RoundedRectangle(cornerRadius: 16, style: .continuous).strokeBorder(Brand.hairline) }
            }
        }
        .contentShape(Rectangle())
        .accessibilityElement(children: .combine)
        .accessibilityIdentifier("tile-" + tile.id)
    }
}
