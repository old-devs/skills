import SwiftUI

// Main window of "Clipper", a clipboard history app for macOS.
struct ContentView: View {
    @State private var showSettings = false
    @State private var items: [String] = ["Hello", "World"]

    var body: some View {
        NavigationStack {
            List(items, id: \.self) { item in
                Text(item)
                    .font(.system(size: 16))
                    .padding(.vertical, 12)
                    .onTapGesture { NSPasteboard.general.setString(item, forType: .string) }
            }
            .navigationTitle("Clipper")
            .toolbar {
                ToolbarItem {
                    Button { showSettings = true } label: { Image(systemName: "gearshape") }
                }
                ToolbarItem {
                    Button { items.removeAll() } label: { Image(systemName: "trash") }
                }
            }
        }
        .sheet(isPresented: $showSettings) { SettingsView() }
    }
}

struct SettingsView: View {
    @Environment(\.dismiss) private var dismiss
    @State private var launchAtLogin = false
    @State private var showInMenuBar = true
    @State private var playSound = true
    @State private var ignorePasswords = true
    @State private var historySize = 50
    @State private var theme = "System"
    @State private var hotkey = "⌥⌘V"

    var body: some View {
        VStack(alignment: .leading, spacing: 20) {
            Text("PREFERENCES")
                .font(.system(size: 28, weight: .heavy))
                .foregroundColor(Color(red: 0.1, green: 0.4, blue: 0.9))

            Toggle("Launch At Login", isOn: $launchAtLogin).toggleStyle(.switch)
            Toggle("Show In Menu Bar", isOn: $showInMenuBar).toggleStyle(.switch)
            Toggle("Play Sound", isOn: $playSound).toggleStyle(.switch)
            Toggle("Ignore Passwords", isOn: $ignorePasswords).toggleStyle(.switch)

            Text("History size").font(.system(size: 9))
            Picker("", selection: $historySize) {
                ForEach([10, 20, 50, 100, 200, 500, 1000, 5000], id: \.self) { Text("\($0)") }
            }
            .pickerStyle(.segmented)

            Text("Theme")
            Picker("", selection: $theme) {
                Text("Light").tag("Light"); Text("Dark").tag("Dark"); Text("System").tag("System")
            }
            .pickerStyle(.segmented)

            Text("Hotkey: \(hotkey)")

            Button("Clear History") { }
                .foregroundColor(.red)

            HStack {
                Button { } label: { Image(systemName: "questionmark.circle") }
                    .frame(width: 44, height: 44)
                Spacer()
                Button("Cancel") { dismiss() }
                Button("Apply") { dismiss() }
                Button("OK") { dismiss() }
                    .buttonStyle(.borderedProminent)
            }
        }
        .padding(40)
        .frame(width: 600, height: 700)
        .background(Color(red: 0.95, green: 0.95, blue: 0.97))
        .cornerRadius(24)
        .shadow(radius: 20)
    }
}
