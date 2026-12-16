import SwiftUI
import BayCountyKit

/// Civic Ledger novice-first property tax sheet: interactive district switcher, assessed value slider, Homestead toggle,
/// plain-English cents breakdown, 7-year trend bars, and a collapsible drawer for raw millage rates & tax tools.
struct TaxBillView: View {
    @Environment(AppStore.self) private var store
    @AppStorage("taxDistrict") private var savedDistrict = ""
    var districtID: String?

    @State private var pickedDistrictID: String?
    @State private var homeValue: Double = HomeTiles.sampleValue
    @State private var homestead = true
    @State private var showDeeper = false

    private func activeDistrict(_ m: TaxModel) -> TaxModel.District? {
        let target = pickedDistrictID ?? districtID ?? savedDistrict
        return m.districts.first(where: { $0.id == target })
            ?? m.districts.first(where: { $0.id == savedDistrict })
            ?? m.districts.first
    }

    var body: some View {
        ScrollView {
            if let m = store.taxModel, let d = activeDistrict(m) {
                content(m, d)
            } else {
                ProgressView().frame(maxWidth: .infinity).padding(.top, 80)
            }
        }
        .background(Brand.canvas)
        .navigationTitle("Your tax bill")
        .navigationBarTitleDisplayMode(.inline)
        .task { await store.loadTax() }
    }

    private func content(_ m: TaxModel, _ d: TaxModel.District) -> some View {
        let e = TaxCalculator.estimate(model: m, district: d, value: homeValue, homestead: homestead)
        let name: (String) -> String = { g in g == "city" ? TaxCalculator.cityName(model: m, district: d) : m.groupName(g) }
        let change: Double? = e.trend.count >= 2 ? e.trend[e.trend.count - 1].total - e.trend[e.trend.count - 2].total : nil
        let latestMills = d.total.last ?? 0
        let monthly = (e.total / 12.0).rounded()

        return VStack(alignment: .leading, spacing: 18) {
            // Archival Header & District Picker Pill
            VStack(alignment: .leading, spacing: 10) {
                Text("YOUR PROPERTY TAX · \(e.trend.last?.fy ?? "")".uppercased())
                    .font(.system(size: 10.5, weight: .semibold, design: .monospaced))
                    .tracking(0.8)
                    .foregroundStyle(Brand.salmon)

                Menu {
                    ForEach(m.districts) { dist in
                        Button {
                            pickedDistrictID = dist.id
                        } label: {
                            HStack {
                                Text(dist.label)
                                if dist.id == d.id { Image(systemName: "checkmark") }
                            }
                        }
                    }
                } label: {
                    HStack(spacing: 6) {
                        Circle().fill(Brand.salmon).frame(width: 7, height: 7)
                        Text("\(d.label) · \(String(format: "%.4f", latestMills)) mills")
                            .font(.subheadline.weight(.semibold))
                            .monospacedDigit()
                            .lineLimit(1)
                        Image(systemName: "chevron.down")
                            .font(.caption2.weight(.bold))
                            .foregroundStyle(.secondary)
                    }
                    .foregroundStyle(.primary)
                    .padding(.horizontal, 12)
                    .frame(minHeight: 38)
                    .background(Brand.surface, in: Capsule())
                    .overlay { Capsule().strokeBorder(Brand.navy.opacity(0.65), lineWidth: 1.5) }
                }
                .accessibilityLabel("Tax district: \(d.label), \(String(format: "%.4f", latestMills)) mills. Tap to compare districts.")
            }

            // Hero Archival Total Card
            VStack(alignment: .leading, spacing: 14) {
                HStack(alignment: .firstTextBaseline, spacing: 10) {
                    Text(Format.money(e.total))
                        .font(.system(size: 40, weight: .bold, design: .serif))
                        .monospacedDigit()
                    Spacer(minLength: 6)
                    CivicPill(text: "\(Format.money(monthly)) / mo", tone: Brand.good)
                }

                Text("Estimated for a \(Format.compactMoney(homeValue)) home \(homestead ? "with" : "without") Florida Homestead in \(d.label).")
                    .font(.subheadline)
                    .foregroundStyle(.secondary)
                    .fixedSize(horizontal: false, vertical: true)

                StackBar(parts: e.byGroup.map { (name($0.group), $0.amount, TaxColors.color($0.group)) })
            }
            .padding(16)
            .background(Brand.surface, in: RoundedRectangle(cornerRadius: 16, style: .continuous))
            .overlay {
                RoundedRectangle(cornerRadius: 16, style: .continuous)
                    .strokeBorder(Brand.navy.opacity(0.7), lineWidth: 1.5)
            }
            .accessibilityElement(children: .combine)

            // Interactive Home Value Slider + Homestead Toggle
            VStack(alignment: .leading, spacing: 12) {
                HStack {
                    Text("Assessed home value")
                        .font(.subheadline.weight(.semibold))
                    Spacer()
                    Text(Format.money(homeValue))
                        .font(.system(size: 16, weight: .bold, design: .monospaced))
                        .foregroundStyle(Brand.navy)
                }

                Slider(value: $homeValue, in: 100_000...750_000, step: 10_000)
                    .tint(Brand.salmon)
                    .accessibilityLabel("Assessed home value")

                HStack {
                    Text("$100K").font(.caption2.monospaced()).foregroundStyle(.secondary)
                    Spacer()
                    Text("Drag to match your home").font(.caption2).foregroundStyle(.secondary)
                    Spacer()
                    Text("$750K").font(.caption2.monospaced()).foregroundStyle(.secondary)
                }

                RowDivider()

                Button {
                    homestead.toggle()
                } label: {
                    HStack(spacing: 10) {
                        VStack(alignment: .leading, spacing: 2) {
                            Text("Florida Homestead Exemption")
                                .font(.subheadline.weight(.semibold))
                                .foregroundStyle(.primary)
                            Text("Up to $50,000 off taxable value for primary residents")
                                .font(.caption)
                                .foregroundStyle(.secondary)
                        }
                        Spacer()
                        CivicPill(
                            text: homestead ? "Included" : "Off",
                            tone: homestead ? Brand.good : .secondary
                        )
                    }
                    .contentShape(Rectangle())
                }
                .buttonStyle(.plain)
            }
            .padding(16)
            .card(16)

            // Plain-English Cents Breakdown
            VStack(alignment: .leading, spacing: 10) {
                Text("WHERE EVERY DOLLAR GOES")
                    .font(.system(size: 10.5, weight: .semibold, design: .monospaced))
                    .tracking(0.8)
                    .foregroundStyle(.secondary)

                VStack(spacing: 0) {
                    ForEach(Array(e.byGroup.enumerated()), id: \.element.id) { idx, g in
                        let pct = e.total > 0 ? Int((g.amount / e.total * 100).rounded()) : 0
                        let pctText = (g.amount > 0 && pct == 0) ? "<1%" : "\(pct)%"
                        let centsText = (g.amount > 0 && pct == 0) ? "Under 1¢ of every tax dollar" : "\(pct)¢ of every tax dollar"
                        HStack(spacing: 12) {
                            RoundedRectangle(cornerRadius: 3)
                                .fill(TaxColors.color(g.group))
                                .frame(width: 4, height: 34)
                            VStack(alignment: .leading, spacing: 2) {
                                Text(name(g.group))
                                    .font(.subheadline.weight(.semibold))
                                    .foregroundStyle(.primary)
                                Text(centsText)
                                    .font(.caption)
                                    .foregroundStyle(.secondary)
                            }
                            Spacer()
                            VStack(alignment: .trailing, spacing: 2) {
                                Text(Format.money(g.amount))
                                    .font(.subheadline.weight(.bold))
                                    .monospacedDigit()
                                Text(pctText)
                                    .font(.caption.monospaced())
                                    .foregroundStyle(.secondary)
                            }
                        }
                        .padding(.horizontal, 14)
                        .padding(.vertical, 11)
                        .accessibilityElement(children: .combine)
                        if idx < e.byGroup.count - 1 { RowDivider(inset: 30) }
                    }
                }
                .card(16)
            }

            // 7-Year Trend Mini Bar Chart
            if !e.trend.isEmpty {
                let maxTotal = max(e.trend.map(\.total).max() ?? 1, 1)
                VStack(alignment: .leading, spacing: 10) {
                    HStack(alignment: .firstTextBaseline) {
                        Text("TAX HISTORY · SAME HOME VALUE")
                            .font(.system(size: 10.5, weight: .semibold, design: .monospaced))
                            .tracking(0.8)
                            .foregroundStyle(.secondary)
                        Spacer()
                        if let change, abs(change) >= 1 {
                            CivicPill(
                                text: "\(change > 0 ? "Up" : "Down") \(Format.money(abs(change))) YoY",
                                tone: change > 0 ? Brand.salmon : Brand.good
                            )
                        }
                    }

                    VStack(alignment: .leading, spacing: 12) {
                        HStack(alignment: .bottom, spacing: 8) {
                            ForEach(Array(e.trend.enumerated()), id: \.offset) { idx, yr in
                                let isLatest = idx == e.trend.count - 1
                                let barHeight = max(14, CGFloat(yr.total / maxTotal) * 68)
                                let shortFY = yr.fy.replacingOccurrences(of: "FY20", with: "'").replacingOccurrences(of: "FY", with: "")
                                VStack(spacing: 4) {
                                    if idx == 0 || isLatest {
                                        Text(Format.compactMoney(yr.total))
                                            .font(.system(size: 9.5, weight: isLatest ? .bold : .medium, design: .monospaced))
                                            .foregroundStyle(isLatest ? Brand.salmon : .secondary)
                                            .lineLimit(1)
                                    }
                                    RoundedRectangle(cornerRadius: 4, style: .continuous)
                                        .fill(isLatest ? Brand.salmon : Brand.good.opacity(0.65))
                                        .frame(height: barHeight)
                                    Text(shortFY)
                                        .font(.system(size: 10, weight: isLatest ? .bold : .medium, design: .monospaced))
                                        .foregroundStyle(isLatest ? .primary : .secondary)
                                }
                                .frame(maxWidth: .infinity)
                            }
                        }
                        .frame(minHeight: 104, alignment: .bottom)

                        if let change, abs(change) >= 1 {
                            Text("\(change > 0 ? "Up" : "Down") \(Format.money(abs(change))) from last year for the same \(Format.compactMoney(homeValue)) home.")
                                .font(.caption)
                                .foregroundStyle(.secondary)
                        }
                    }
                    .padding(16)
                    .card(16)
                }
            }

            // Collapsible Raw Millage & Dataset Drawer
            VStack(alignment: .leading, spacing: 10) {
                Button {
                    withAnimation(.snappy(duration: 0.2)) { showDeeper.toggle() }
                } label: {
                    HStack(spacing: 10) {
                        Image(systemName: "slider.horizontal.3")
                            .font(.subheadline.weight(.semibold))
                            .foregroundStyle(Brand.navy)
                        VStack(alignment: .leading, spacing: 2) {
                            Text("Dig into millage rates & 5 tax tools")
                                .font(.subheadline.weight(.semibold))
                                .foregroundStyle(.primary)
                            Text("Line-by-line table, Amendment 3, fees & exemptions")
                                .font(.caption)
                                .foregroundStyle(.secondary)
                        }
                        Spacer()
                        Image(systemName: showDeeper ? "chevron.up" : "chevron.down")
                            .font(.caption.weight(.bold))
                            .foregroundStyle(.secondary)
                    }
                    .padding(14)
                    .background(Brand.sunken, in: RoundedRectangle(cornerRadius: 14, style: .continuous))
                    .overlay {
                        RoundedRectangle(cornerRadius: 14, style: .continuous)
                            .strokeBorder(Brand.hairline, lineWidth: 1)
                    }
                }
                .buttonStyle(.plain)

                if showDeeper {
                    CardList {
                        if let home = store.home {
                            RouteRow(route: .address(home), title: "Exact estimate for your home", detail: home.display, symbol: "house")
                            RowDivider(inset: 50)
                        }
                        RouteRow(route: .taxCalculator(districtID: d.id, value: homeValue, homestead: homestead), title: "Every line & millage rate", symbol: "percent")
                        RowDivider(inset: 50)
                        RouteRow(route: .amendment3(districtID: d.id, value: homeValue, homestead: homestead), title: "Amendment 3 tax forecast", symbol: "sparkles")
                        RowDivider(inset: 50)
                        RouteRow(route: .dataset("fees-assessments"), title: "Fees on your bill", symbol: "doc.plaintext")
                        RowDivider(inset: 50)
                        RouteRow(route: .dataset("property-tax-exemptions"), title: "Exemptions you may qualify for", symbol: "checkmark.shield")
                        RowDivider(inset: 50)
                        RouteRow(route: .dataset("property-tax-rates"), title: "Who set these rates", detail: "Every taxing authority, by year", symbol: "chart.line.uptrend.xyaxis")
                    }
                }
            }
        }
        .padding(.horizontal, 16)
        .padding(.vertical, 12)
        .padding(.bottom, 84)
    }
}
