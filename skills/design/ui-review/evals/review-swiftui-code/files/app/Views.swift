import SwiftUI

struct AccountsView: View {
    @Environment(LedgerStore.self) private var store
    @State private var path: [Account] = []

    var body: some View {
        NavigationStack(path: $path) {
            ScrollView {
                VStack(spacing: 16) {
                    ForEach(store.accounts) { account in
                        VStack(alignment: .leading) {
                            Text(account.name).font(.system(size: 20, weight: .bold))
                            Text(account.balance, format: .currency(code: "USD"))
                                .font(.system(size: 17))
                                .foregroundColor(Color(red: 0.2, green: 0.6, blue: 0.3))
                        }
                        .padding(24)
                        .frame(maxWidth: .infinity, alignment: .leading)
                        .background(Color.white)
                        .cornerRadius(20)
                        .shadow(color: .black.opacity(0.15), radius: 16, y: 8)
                        .onTapGesture { path.append(account) }
                    }
                }
                .padding(32)
            }
            .navigationDestination(for: Account.self) { AccountDetail(account: $0) }
            .navigationTitle("Ledger")
        }
    }
}

struct TransactionsView: View {
    @Environment(LedgerStore.self) private var store
    @State private var showSaved = false
    @State private var confirmDelete = false

    var body: some View {
        VStack {
            Table(store.transactions) {
                TableColumn("Title", value: \.title)
                TableColumn("Amount") { Text($0.amount, format: .number) }
                TableColumn("Date") { Text($0.date, style: .date) }
            }
            HStack {
                Spacer()
                Button { showSaved = true } label: { Image(systemName: "square.and.arrow.down") }
                Button { confirmDelete = true } label: { Image(systemName: "trash") }
            }
            .padding(8)
        }
        .alert("Saved!", isPresented: $showSaved) { Button("OK") {} } message: { Text("Your transactions were saved.") }
        .alert("Delete everything?", isPresented: $confirmDelete) {
            Button("Delete") { store.deleteAll() }.keyboardShortcut(.defaultAction)
            Button("Cancel", role: .cancel) {}
        }
    }
}

struct ReportsView: View {
    var body: some View {
        Text("REPORTS COMING SOON").font(.system(size: 9)).foregroundColor(.gray)
    }
}

struct SettingsTab: View {
    @AppStorage("currency") private var currency = "USD"
    @AppStorage("darkMode") private var darkMode = false
    var body: some View {
        Form {
            Toggle("Dark Mode", isOn: $darkMode).toggleStyle(.switch)
            TextField("Currency", text: $currency)
            Button("Save") {}
        }
        .padding()
    }
}

struct AccountDetail: View {
    let account: Account
    var body: some View {
        VStack {
            Text(account.name).font(.largeTitle)
            Button("Back") {}
        }
    }
}
