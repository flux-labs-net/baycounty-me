import SwiftUI
import BayCountyKit

/// First launch (and Setup from Home / Place Switcher): Deep Gulf Ink Civic Ledger welcome header,
/// 10-second address lookup, own/rent toggle, and active Bay County selection.
struct HomeSetupView: View {
    @Environment(AppStore.self) private var store
    @Environment(\.dismiss) private var dismiss
    @State private var query = ""
    @State private var results: [AddressMatch] = []
    @State private var picked: AddressMatch?
    @State private var tenure: HomeTiles.Tenure = .own
    @State private var message: String?
    @FocusState private var typing: Bool

    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 20) {
                heroHeader
                VStack(alignment: .leading, spacing: 20) {
                    VStack(alignment: .leading, spacing: 4) {
                        Text("Where do you live?")
                            .font(.system(size: 22, weight: .bold, design: .serif))
                        Text("We use it to show what applies to you: trash day, your officials, your schools. It stays on your phone.")
                            .font(.subheadline).foregroundStyle(.secondary)
                    }

                    addressField

                    VStack(alignment: .leading, spacing: 10) {
                        Text("DO YOU OWN OR RENT?")
                            .font(.system(size: 10.5, weight: .semibold, design: .monospaced))
                            .tracking(0.8)
                            .foregroundStyle(.secondary)
                        TenurePicker(selection: $tenure)
                    }

                    VStack(alignment: .leading, spacing: 8) {
                        Text("ACTIVE CIVIC LEDGER REGIONS")
                            .font(.system(size: 10.5, weight: .semibold, design: .monospaced))
                            .tracking(0.8)
                            .foregroundStyle(.secondary)
                        HStack {
                            VStack(alignment: .leading, spacing: 2) {
                                Text("Bay County, Florida")
                                    .font(.system(size: 15, weight: .bold, design: .serif))
                                Text("All 8 cities · 100+ verified daily datasets")
                                    .font(.caption).foregroundStyle(.secondary)
                            }
                            Spacer()
                            CivicPill(text: "Selected ✓", tone: Brand.salmon)
                        }
                        .padding(14)
                        .background(Brand.surface, in: RoundedRectangle(cornerRadius: 14, style: .continuous))
                        .overlay { RoundedRectangle(cornerRadius: 14, style: .continuous).strokeBorder(Brand.navy.opacity(0.75), lineWidth: 1.5) }

                        Text("Expanding across Florida & the US: upcoming counties appear automatically.")
                            .font(.caption).foregroundStyle(.secondary)
                            .padding(.horizontal, 4)
                    }
                }
                .padding(.horizontal, 18)
                .padding(.bottom, 24)
            }
        }
        .ignoresSafeArea(edges: .top)
        .background(Brand.canvas)
        .safeAreaInset(edge: .bottom) {
            VStack(spacing: 4) {
                Button { finish(save: true) } label: {
                    Text("Continue")
                        .font(.headline)
                        .foregroundStyle(.white)
                        .frame(maxWidth: .infinity, minHeight: 52)
                        .background(Color(red: 0.067, green: 0.133, blue: 0.212), in: RoundedRectangle(cornerRadius: 14, style: .continuous))
                }
                .buttonStyle(PressScale())
                .accessibilityIdentifier("setupContinue")
                Button("Skip for now · Browse countywide") { finish(save: false) }
                    .font(.subheadline).foregroundStyle(.secondary).frame(minHeight: 42)
            }
            .padding(.horizontal, 18).padding(.top, 10).padding(.bottom, 4)
            .background(Brand.canvas)
        }
        .task(id: query) { await search() }
        .onAppear {
            picked = store.home
            if let t = store.tenure { tenure = t }
        }
    }

    private var heroHeader: some View {
        VStack(alignment: .leading, spacing: 12) {
            HStack(spacing: 10) {
                CivicLedgerMark(size: 34)
                VStack(alignment: .leading, spacing: 1) {
                    Text("WELCOME TO")
                        .font(.system(size: 10, weight: .semibold, design: .monospaced))
                        .tracking(1.0)
                        .foregroundStyle(Color(red: 0.941, green: 0.482, blue: 0.431))
                    Text("Civic Ledger")
                        .font(.system(size: 18, weight: .bold, design: .serif))
                        .foregroundStyle(Color(red: 0.988, green: 0.984, blue: 0.969))
                }
            }
            .padding(.top, 54)

            Text("Every public record for your street, in plain English.")
                .font(.system(size: 25, weight: .bold, design: .serif))
                .foregroundStyle(Color(red: 0.988, green: 0.984, blue: 0.969))
                .fixedSize(horizontal: false, vertical: true)

            Text("Taxes, beach flags, trash day, schools, restaurant grades, and how your local officials vote.")
                .font(.subheadline)
                .foregroundStyle(Color(red: 0.92, green: 0.94, blue: 0.97).opacity(0.78))
                .fixedSize(horizontal: false, vertical: true)
        }
        .frame(maxWidth: .infinity, alignment: .leading)
        .padding(.horizontal, 18)
        .padding(.bottom, 22)
        .background(
            Color(red: 0.067, green: 0.133, blue: 0.212),
            in: UnevenRoundedRectangle(topLeadingRadius: 0, bottomLeadingRadius: 26, bottomTrailingRadius: 26, topTrailingRadius: 0, style: .continuous)
        )
    }

    @ViewBuilder private var addressField: some View {
        VStack(alignment: .leading, spacing: 8) {
            Text("STREET ADDRESS")
                .font(.system(size: 10.5, weight: .semibold, design: .monospaced))
                .tracking(0.8)
                .foregroundStyle(.secondary)
            if let p = picked, query.isEmpty {
                HStack(spacing: 12) {
                    Image(systemName: "house.fill").foregroundStyle(Brand.salmon)
                    VStack(alignment: .leading, spacing: 2) {
                        Text(p.display).font(.body.weight(.semibold))
                        Text(p.subtitle).font(.caption).foregroundStyle(.secondary)
                    }
                    Spacer(minLength: 0)
                    Button("Change") { picked = nil; typing = true }.font(.subheadline.weight(.semibold)).foregroundStyle(Brand.navy)
                }
                .padding(14)
                .background(Brand.surface, in: RoundedRectangle(cornerRadius: 14, style: .continuous))
                .overlay { RoundedRectangle(cornerRadius: 14, style: .continuous).strokeBorder(Brand.navy.opacity(0.8), lineWidth: 1.5) }
            } else {
                TextField("e.g. 825 Ohio Ave", text: $query)
                    .textContentType(.fullStreetAddress).autocorrectionDisabled().focused($typing)
                    .padding(.horizontal, 14).frame(minHeight: 50)
                    .background(Brand.surface, in: RoundedRectangle(cornerRadius: 13, style: .continuous))
                    .overlay { RoundedRectangle(cornerRadius: 13, style: .continuous).strokeBorder(Brand.navy.opacity(0.85), lineWidth: 1.5) }
                    .accessibilityLabel("Street address")
                if let message { Text(message).font(.caption).foregroundStyle(.secondary) }
                if !results.isEmpty {
                    CardList {
                        ForEach(results.prefix(5)) { m in
                            Button { picked = m; query = ""; results = []; typing = false } label: {
                                VStack(alignment: .leading, spacing: 2) {
                                    Text(m.display).font(.body.weight(.medium)).foregroundStyle(.primary)
                                    Text(m.subtitle).font(.caption).foregroundStyle(.secondary)
                                }
                                .frame(maxWidth: .infinity, alignment: .leading)
                                .padding(.horizontal, 14).padding(.vertical, 10).contentShape(Rectangle())
                            }
                            .buttonStyle(.plain)
                            if m.id != results.prefix(5).last?.id { RowDivider(inset: 14) }
                        }
                    }
                }
            }
        }
    }

    private func finish(save: Bool) {
        if save {
            if let picked { store.home = picked }
            store.tenure = tenure
        }
        store.setupSeen = true
        dismiss()
    }

    private func search() async {
        let q = query.trimmingCharacters(in: .whitespaces)
        guard q.count >= 3 else { results = []; message = nil; return }
        try? await Task.sleep(for: .milliseconds(300))
        guard !Task.isCancelled else { return }
        guard AddressParser.parse(q).map({ !$0.tokens.isEmpty }) ?? false else {
            results = []; message = "Start with the house number, then the street (for example \"1614 Ohio\")."
            return
        }
        do {
            let r = try await store.gis.search(q)
            guard !Task.isCancelled else { return }
            results = r.matches
            message = r.matches.isEmpty ? "No matching Bay County address. Try just the number and street name." : nil
        } catch {
            guard !Task.isCancelled else { return }
            message = "Bay County's map server didn't answer. Try again in a moment."
        }
    }
}

/// Own, rent, or rather not say: three cards with a check on the picked one. Used on setup and in My home.
struct TenurePicker: View {
    @Binding var selection: HomeTiles.Tenure

    var body: some View {
        VStack(spacing: 10) {
            ForEach(HomeTiles.Tenure.allCases, id: \.self) { t in
                Button { selection = t } label: {
                    HStack(alignment: .top, spacing: 12) {
                        Image(systemName: selection == t ? "largecircle.fill.circle" : "circle")
                            .font(.title3).foregroundStyle(selection == t ? Brand.salmon : .secondary)
                        VStack(alignment: .leading, spacing: 2) {
                            Text(t.label).font(.body.weight(.semibold)).foregroundStyle(.primary)
                            Text(t.detail).font(.caption).foregroundStyle(.secondary).multilineTextAlignment(.leading)
                        }
                        Spacer(minLength: 0)
                    }
                    .padding(14)
                    .card(14)
                    .overlay {
                        RoundedRectangle(cornerRadius: 14, style: .continuous)
                            .strokeBorder(selection == t ? Brand.navy : .clear, lineWidth: 1.5)
                    }
                    .contentShape(Rectangle())
                }
                .buttonStyle(.plain)
                .accessibilityAddTraits(selection == t ? [.isSelected] : [])
            }
        }
    }
}
