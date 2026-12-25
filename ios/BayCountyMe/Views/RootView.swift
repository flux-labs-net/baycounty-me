import SwiftUI
import BayCountyKit

struct RootView: View {
    @Environment(AppStore.self) private var store
    @State private var homePath: [Route] = []
    @State private var explorePath: [Route] = []
    @State private var searchPath: [Route] = []

    private var showDock: Bool {
        switch store.tab {
        case .home: return homePath.isEmpty
        case .living: return explorePath.isEmpty
        case .search: return searchPath.isEmpty
        case .money, .decides: return false
        }
    }

    var body: some View {
        @Bindable var store = store
        ZStack(alignment: .bottom) {
            Group {
                switch store.tab {
                case .home:
                    HomeView(path: $homePath)
                case .living:
                    CivicExploreView(path: $explorePath)
                case .search:
                    NavigationStack(path: $searchPath) {
                        SearchView().withRoutes()
                    }
                case .money:
                    MoneyView()
                case .decides:
                    GovernmentsView()
                }
            }
            .frame(maxWidth: .infinity, maxHeight: .infinity)

            if showDock {
                CivicFloatingDock(selection: $store.tab) { picked in
                    if picked == store.tab {
                        switch picked {
                        case .home: homePath = []
                        case .living: explorePath = []
                        case .search: searchPath = []
                        case .money, .decides: break
                        }
                    } else {
                        store.tab = picked
                    }
                }
                .transition(.move(edge: .bottom).combined(with: .opacity))
            }
        }
        .animation(.snappy(duration: 0.22), value: showDock)
        .sheet(item: $store.presentedPage) { page in
            SafariView(url: page.url).ignoresSafeArea()
        }
        .sheet(item: $store.presentedTerm) { term in
            TermSheet(term: term)
        }
        // First launch: where you live and whether you own or rent, which sets what the Home tab leads with.
        .fullScreenCover(isPresented: Binding(get: { !store.setupSeen }, set: { if !$0 { store.setupSeen = true } })) {
            HomeSetupView()
        }
        .onChange(of: store.tab, initial: true) { _, t in
            let names: [AppStore.Tab: String] = [.home: "today", .living: "living", .money: "money", .decides: "decides", .search: "search"]
            store.usage.viewed("tab/" + (names[t] ?? "today"))
        }
        // Signed in: the account's saved home is the phone's address too (Today card, tax bill, trash day), so it
        // follows the resident to any phone. Signing out leaves the phone's address as it was.
        .task { if AccountManager.shared.signedIn, AccountManager.shared.me == nil { await AccountManager.shared.refresh() } }
        .onChange(of: AccountManager.shared.me?.home, initial: true) { _, home in
            if let m = home?.addressMatch, store.home?.id != m.id || store.home?.point != m.point { store.home = m }
        }
    }
}
