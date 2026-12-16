import SwiftUI
import BayCountyKit

/// Civic Ledger Archival Monogram ("CL" over terracotta ledger rule & emerald notch), used in mastheads & onboarding.
struct CivicLedgerMark: View {
    var size: CGFloat = 28

    var body: some View {
        let r = size * 0.25
        ZStack {
            RoundedRectangle(cornerRadius: r, style: .continuous)
                .fill(Color(red: 0.067, green: 0.133, blue: 0.212))
                .overlay {
                    RoundedRectangle(cornerRadius: r, style: .continuous)
                        .strokeBorder(Color.white.opacity(0.18), lineWidth: 1)
                }
            VStack(spacing: size * 0.06) {
                Text("CL")
                    .font(.system(size: size * 0.44, weight: .bold, design: .serif))
                    .tracking(-0.5)
                    .foregroundStyle(Color(red: 0.988, green: 0.984, blue: 0.969))
                HStack(spacing: size * 0.08) {
                    Capsule().fill(Brand.salmon).frame(width: size * 0.42, height: max(2, size * 0.085))
                    Capsule().fill(Color(red: 0.220, green: 0.776, blue: 0.706)).frame(width: size * 0.14, height: max(2, size * 0.085))
                }
            }
        }
        .frame(width: size, height: size)
        .accessibilityHidden(true)
    }
}

/// Compact monospace badge/pill used across Civic Ledger archival cards.
struct CivicPill: View {
    let text: String
    var tone: Color = Brand.navy
    var filled = false

    var body: some View {
        Text(text)
            .font(.system(size: 11, weight: .semibold, design: .monospaced))
            .lineLimit(1)
            .padding(.horizontal, 9)
            .padding(.vertical, 4)
            .foregroundStyle(filled ? Color.white : tone)
            .background(filled ? tone : tone.opacity(0.12), in: Capsule())
    }
}

/// Editorial masthead replacing stock inline navigation bars on Home:
/// quiet Civic Ledger brand lockup on left + interactive place switcher pill & quick actions on right.
struct CivicMasthead: View {
    let placeLabel: String
    var hasAlerts = false
    var signedIn = false
    var simpleMode: Bool? = nil
    var onToggleMode: (() -> Void)? = nil
    let onBrandTap: () -> Void
    let onPlaceTap: () -> Void
    let onAccountTap: () -> Void
    let onAlertsTap: () -> Void

    var body: some View {
        VStack(spacing: 10) {
            HStack(spacing: 8) {
                Button(action: onBrandTap) {
                    HStack(spacing: 8) {
                        CivicLedgerMark(size: 26)
                        Text("Civic Ledger")
                            .font(.system(size: 18, weight: .bold, design: .serif))
                            .foregroundStyle(.primary)
                            .lineLimit(1)
                    }
                    .contentShape(Rectangle())
                }
                .buttonStyle(.plain)
                .layoutPriority(1)
                .accessibilityLabel("About Civic Ledger")

                Spacer(minLength: 4)

                Button(action: onPlaceTap) {
                    HStack(spacing: 6) {
                        Circle().fill(Brand.salmon).frame(width: 7, height: 7)
                        Text(placeLabel)
                            .font(.subheadline.weight(.semibold))
                            .lineLimit(1)
                            .truncationMode(.tail)
                        Image(systemName: "chevron.down")
                            .font(.caption2.weight(.bold))
                            .foregroundStyle(.secondary)
                    }
                    .foregroundStyle(.primary)
                    .padding(.horizontal, 11)
                    .frame(minHeight: 36)
                    .background(Brand.surface, in: Capsule())
                    .overlay { Capsule().strokeBorder(Brand.navy.opacity(0.65), lineWidth: 1.5) }
                }
                .buttonStyle(PressScale())
                .accessibilityIdentifier("placeSwitcherButton")
                .accessibilityLabel("Switch place, currently \(placeLabel)")

                Button(action: onAlertsTap) {
                    ZStack(alignment: .topTrailing) {
                        CivicIcon(kind: .alerts, size: 17)
                            .frame(width: 36, height: 36)
                            .background(Brand.surface, in: Circle())
                            .overlay { Circle().strokeBorder(Brand.hairline, lineWidth: 1) }
                        if hasAlerts {
                            Circle().fill(Brand.salmon).frame(width: 9, height: 9).offset(x: -2, y: 2)
                        }
                    }
                }
                .buttonStyle(.plain)
                .layoutPriority(1)
                .accessibilityLabel("Emergencies and alerts")

                Button(action: onAccountTap) {
                    Image(systemName: signedIn ? "person.fill" : "person")
                        .font(.subheadline.weight(.semibold))
                        .foregroundStyle(signedIn ? Color.white : .primary)
                        .frame(width: 36, height: 36)
                        .background(signedIn ? Brand.navyFill : Brand.surface, in: Circle())
                        .overlay { Circle().strokeBorder(signedIn ? Brand.navyFill : Brand.hairline, lineWidth: 1) }
                }
                .buttonStyle(.plain)
                .layoutPriority(1)
                .accessibilityLabel(signedIn ? "My home" : "Sign in")
            }

            Rectangle().fill(Brand.navy.opacity(0.85)).frame(height: 1.5)

            if let simpleMode, let onToggleMode {
                HStack(spacing: 8) {
                    Text(simpleMode ? "CALM VIEW · 4 EVERYDAY ANSWERS" : "FULL VIEW · ALL CARDS & EVENTS")
                        .font(.system(size: 10, weight: .semibold, design: .monospaced))
                        .tracking(0.6)
                        .foregroundStyle(.secondary)
                        .lineLimit(1)
                    Spacer(minLength: 6)
                    Button(action: onToggleMode) {
                        HStack(spacing: 2) {
                            Text("Simple")
                                .font(.system(size: 10.5, weight: .bold))
                                .padding(.horizontal, 8).padding(.vertical, 4)
                                .foregroundStyle(simpleMode ? .white : .secondary)
                                .background(simpleMode ? Brand.good : Color.clear, in: Capsule())
                            Text("Full")
                                .font(.system(size: 10.5, weight: .bold))
                                .padding(.horizontal, 8).padding(.vertical, 4)
                                .foregroundStyle(!simpleMode ? .white : .secondary)
                                .background(!simpleMode ? Brand.navyFill : Color.clear, in: Capsule())
                        }
                        .padding(2)
                        .background(Brand.sunken, in: Capsule())
                        .overlay { Capsule().strokeBorder(Brand.hairline, lineWidth: 1) }
                    }
                    .buttonStyle(.plain)
                    .accessibilityIdentifier("viewModeToggle")
                    .accessibilityLabel(simpleMode ? "Simple view, tap for full view" : "Full view, tap for simple calm view")
                }
            }
        }
        .padding(.top, 4)
    }
}

/// Non-native floating capsule bottom dock (`My Street` · terracotta `Ask` · `Explore`).
struct CivicFloatingDock: View {
    @Binding var selection: AppStore.Tab
    let onSelect: (AppStore.Tab) -> Void
    @Environment(\.colorScheme) private var scheme

    private var dockBg: Color {
        scheme == .dark ? Color(red: 0.094, green: 0.145, blue: 0.212) : Color(red: 0.067, green: 0.133, blue: 0.212)
    }

    var body: some View {
        HStack(spacing: 6) {
            dockButton(tab: .home, title: "My Street", iconKind: .home, id: "dock-home")
            askButton
            dockButton(tab: .living, title: "Explore", iconKind: .explore, id: "dock-explore")
        }
        .padding(6)
        .background(dockBg, in: Capsule())
        .overlay {
            Capsule().strokeBorder(Color.white.opacity(scheme == .dark ? 0.16 : 0.10), lineWidth: 1)
        }
        .shadow(color: Color.black.opacity(scheme == .dark ? 0.45 : 0.24), radius: 18, y: 8)
        .padding(.horizontal, 16)
        .padding(.bottom, 8)
    }

    private func dockButton(tab: AppStore.Tab, title: String, iconKind: CivicIconKind, id: String) -> some View {
        let active = selection == tab
        return Button { onSelect(tab) } label: {
            HStack(spacing: 6) {
                CivicIcon(kind: iconKind, size: 15, monoWhite: true)
                    .opacity(active ? 1.0 : 0.78)
                Text(title).font(.subheadline.weight(.semibold)).lineLimit(1)
            }
            .foregroundStyle(active ? Color.white : Color.white.opacity(0.75))
            .frame(maxWidth: .infinity, minHeight: 44)
            .background(active ? Color.white.opacity(0.15) : Color.clear, in: Capsule())
            .contentShape(Capsule())
        }
        .buttonStyle(PressScale())
        .accessibilityIdentifier(id)
        .accessibilityAddTraits(active ? .isSelected : [])
    }

    private var askButton: some View {
        let active = selection == .search
        return Button { onSelect(.search) } label: {
            HStack(spacing: 6) {
                CivicIcon(kind: .ask, size: 15, monoWhite: true)
                Text("Ask").font(.subheadline.weight(.bold)).lineLimit(1)
            }
            .foregroundStyle(.white)
            .padding(.horizontal, 20)
            .frame(minHeight: 44)
            .background(Brand.salmon, in: Capsule())
            .overlay {
                if active { Capsule().strokeBorder(Color.white.opacity(0.75), lineWidth: 1.5) }
            }
            .contentShape(Capsule())
        }
        .buttonStyle(PressScale())
        .accessibilityIdentifier("dock-ask")
        .accessibilityAddTraits(active ? .isSelected : [])
    }
}

/// Multi-jurisdiction switcher sheet (`United States / Florida / Bay County / Towns`) keeping multi-county scope
/// one tap away without cluttering the daily novice view.
struct PlaceSwitcherSheet: View {
    @Environment(AppStore.self) private var store
    @Environment(\.dismiss) private var dismiss
    let activeTown: String?
    let onEditHome: () -> Void
    let onSelectGov: (String) -> Void

    private var municipalities: [Government] {
        let order = ["lh", "pc", "pcb", "cw", "sp", "parker", "mb", "county"]
        return store.governments
            .filter { $0.kind == "city" || $0.kind == "county" }
            .sorted {
                let ia = order.firstIndex(of: $0.govID) ?? 99
                let ib = order.firstIndex(of: $1.govID) ?? 99
                return ia != ib ? ia < ib : $0.name < $1.name
            }
    }

    private func estimatedTax(_ gov: Government) -> Double? {
        guard let m = store.taxModel else { return nil }
        let target: String
        switch gov.govID {
        case "lh": target = "Lynn Haven"
        case "pc": target = "Panama City"
        case "pcb": target = "Panama City Beach"
        case "cw": target = "Callaway"
        case "sp": target = "Springfield"
        case "parker": target = "Parker"
        case "mb": target = "Mexico Beach"
        case "county": target = "Unincorporated Bay County"
        default: target = gov.name
        }
        guard let d = m.districts.first(where: { $0.id == target || $0.label.localizedCaseInsensitiveContains(target) }) else { return nil }
        return TaxCalculator.estimate(model: m, district: d, value: HomeTiles.sampleValue, homestead: true).total
    }

    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 16) {
                HStack {
                    VStack(alignment: .leading, spacing: 2) {
                        Text("CIVIC LEDGER · PLACE SCOPE")
                            .font(.system(size: 10.5, weight: .semibold, design: .monospaced))
                            .tracking(0.9)
                            .foregroundStyle(Brand.salmon)
                        Text("Switch Place")
                            .font(.system(size: 26, weight: .bold, design: .serif))
                    }
                    Spacer()
                    Button { dismiss() } label: {
                        Image(systemName: "xmark")
                            .font(.footnote.weight(.bold))
                            .foregroundStyle(.primary)
                            .frame(width: 32, height: 32)
                            .background(Brand.sunken, in: Circle())
                    }
                    .buttonStyle(.plain)
                    .accessibilityLabel("Close place switcher")
                }

                // Multi-tier breadcrumb aligned with /us -> /fl -> /fl/bay web routes
                HStack(spacing: 6) {
                    scopeCrumb("United States", active: false) { dismiss(); store.openSite("/us") }
                    Text("/").font(.caption.monospaced()).foregroundStyle(.secondary)
                    scopeCrumb("Florida", active: false) { dismiss(); store.openSite("/fl") }
                    Text("/").font(.caption.monospaced()).foregroundStyle(.secondary)
                    scopeCrumb("Bay County", active: true) {}
                }

                // Saved Home Street card
                HStack(spacing: 12) {
                    VStack(alignment: .leading, spacing: 3) {
                        Text("YOUR SAVED STREET")
                            .font(.system(size: 10, weight: .semibold, design: .monospaced))
                            .tracking(0.8)
                            .foregroundStyle(Brand.good)
                        if let home = store.home {
                            Text(home.display).font(.subheadline.weight(.semibold))
                            Text(home.subtitle).font(.caption).foregroundStyle(.secondary)
                        } else {
                            Text("No address saved yet").font(.subheadline.weight(.semibold))
                            Text("Add your street for trash day, zones & exact tax slice").font(.caption).foregroundStyle(.secondary)
                        }
                    }
                    Spacer(minLength: 8)
                    Button(store.home == nil ? "Set" : "Edit") {
                        dismiss()
                        onEditHome()
                    }
                    .font(.caption.weight(.bold))
                    .foregroundStyle(.white)
                    .padding(.horizontal, 12).padding(.vertical, 7)
                    .background(Brand.navyFill, in: Capsule())
                }
                .padding(14)
                .background(Brand.surface, in: RoundedRectangle(cornerRadius: 14, style: .continuous))
                .overlay { RoundedRectangle(cornerRadius: 14, style: .continuous).strokeBorder(Brand.navy.opacity(0.65), lineWidth: 1.5) }

                Text("TOWNS & COUNTY IN BAY COUNTY")
                    .font(.system(size: 10.5, weight: .semibold, design: .monospaced))
                    .tracking(0.8)
                    .foregroundStyle(.secondary)
                    .padding(.top, 2)

                VStack(spacing: 8) {
                    ForEach(municipalities) { g in
                        let isHere = activeTown.map { g.name.localizedCaseInsensitiveContains($0) || $0.localizedCaseInsensitiveContains(g.name) } ?? (g.govID == "county")
                        Button {
                            dismiss()
                            onSelectGov(g.govID)
                        } label: {
                            HStack(spacing: 12) {
                                VStack(alignment: .leading, spacing: 2) {
                                    Text(g.name).font(.subheadline.weight(.semibold)).foregroundStyle(.primary)
                                    let sub = [g.population.map { "\(Format.number($0.rounded())) residents" },
                                               g.budgetTotal.map { "\(Format.compactMoney($0)) budget" }].compactMap { $0 }.joined(separator: " · ")
                                    if !sub.isEmpty {
                                        Text(sub).font(.caption).foregroundStyle(.secondary)
                                    }
                                }
                                Spacer(minLength: 8)
                                if let est = estimatedTax(g) {
                                    CivicPill(text: isHere ? "\(Format.money(est)) · Here" : Format.money(est),
                                              tone: isHere ? Brand.salmon : .secondary, filled: false)
                                } else if isHere {
                                    CivicPill(text: "Here", tone: Brand.salmon)
                                }
                                Image(systemName: "chevron.right").font(.caption.weight(.semibold)).foregroundStyle(.tertiary)
                            }
                            .padding(.horizontal, 14).padding(.vertical, 12)
                            .background(isHere ? Brand.salmon.opacity(0.08) : Brand.surface,
                                        in: RoundedRectangle(cornerRadius: 13, style: .continuous))
                            .overlay {
                                RoundedRectangle(cornerRadius: 13, style: .continuous)
                                    .strokeBorder(isHere ? Brand.salmon : Brand.hairline, lineWidth: isHere ? 1.5 : 1)
                            }
                        }
                        .buttonStyle(.plain)
                    }
                }

                Button {
                    dismiss()
                    store.openSite("/fl")
                } label: {
                    HStack {
                        VStack(alignment: .leading, spacing: 2) {
                            Text("Browse Florida (/fl) or United States (/us)")
                                .font(.subheadline.weight(.semibold)).foregroundStyle(.primary)
                            Text("See state benchmarks & upcoming Civic Ledger counties")
                                .font(.caption).foregroundStyle(.secondary)
                        }
                        Spacer()
                        Image(systemName: "arrow.up.right").font(.caption.weight(.bold)).foregroundStyle(Brand.salmon)
                    }
                    .padding(14)
                    .background(Brand.sunken, in: RoundedRectangle(cornerRadius: 13, style: .continuous))
                    .overlay { RoundedRectangle(cornerRadius: 13, style: .continuous).strokeBorder(Brand.hairline, lineWidth: 1) }
                }
                .buttonStyle(.plain)
            }
            .padding(18)
        }
        .background(Brand.canvas)
        .presentationDragIndicator(.visible)
        .presentationDetents([.large])
    }

    private func scopeCrumb(_ label: String, active: Bool, action: @escaping () -> Void) -> some View {
        Button(action: action) {
            Text(label)
                .font(.system(size: 11.5, weight: active ? .bold : .medium, design: .monospaced))
                .foregroundStyle(active ? .white : .secondary)
                .padding(.horizontal, 10).padding(.vertical, 6)
                .background(active ? Brand.navyFill : Brand.sunken, in: RoundedRectangle(cornerRadius: 8, style: .continuous))
        }
        .buttonStyle(.plain)
    }
}
