import SwiftUI

// "Ledger": a personal finance app for macOS (target: macOS 14).

@main
struct LedgerApp: App {
    @State private var store = LedgerStore()

    var body: some Scene {
        WindowGroup {
            RootView()
                .environment(store)
                .frame(width: 1000, height: 700)
        }
        .windowResizability(.contentSize)
    }
}

@Observable
final class LedgerStore {
    var accounts: [Account] = Account.samples
    var transactions: [Transaction] = Transaction.samples
    func deleteAll() { transactions.removeAll() }
}

struct Account: Identifiable, Hashable { let id = UUID(); var name: String; var balance: Double
    static let samples = [Account(name: "Checking", balance: 1200), Account(name: "Savings", balance: 8000)] }
struct Transaction: Identifiable, Hashable { let id = UUID(); var title: String; var amount: Double; var date: Date
    static let samples = [Transaction(title: "Coffee", amount: -4.5, date: .now), Transaction(title: "Salary", amount: 3000, date: .now)] }

struct RootView: View {
    var body: some View {
        TabView {
            AccountsView().tabItem { Label("Accounts", systemImage: "building.columns") }
            TransactionsView().tabItem { Label("Transactions", systemImage: "list.bullet") }
            ReportsView().tabItem { Label("Reports", systemImage: "chart.pie") }
            SettingsTab().tabItem { Label("Settings", systemImage: "gearshape") }
        }
    }
}
