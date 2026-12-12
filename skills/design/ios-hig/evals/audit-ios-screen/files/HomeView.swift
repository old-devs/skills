import SwiftUI
import UserNotifications

// "Recipes": home screen of an iPhone recipe app (iOS 17+).
struct HomeView: View {
    @State private var menuOpen = false
    @State private var showToast = false
    @State private var favorites: Set<String> = []
    let recipes = ["Pancakes", "Borscht", "Caesar salad", "Pad thai", "Tiramisu"]

    var body: some View {
        ZStack(alignment: .leading) {
            VStack(spacing: 0) {
                HStack {
                    Button { menuOpen.toggle() } label: { Image(systemName: "line.3.horizontal") }
                        .frame(width: 28, height: 28)
                    Text("RECIPES").font(.system(size: 22, weight: .black))
                    Spacer()
                }
                .padding()
                .background(Color(red: 1.0, green: 0.42, blue: 0.21))
                .foregroundColor(.white)

                ScrollView {
                    ForEach(recipes, id: \.self) { recipe in
                        HStack {
                            Image(systemName: favorites.contains(recipe) ? "checkmark.square.fill" : "square")
                                .onTapGesture { toggle(recipe) }
                            Text(recipe).font(.system(size: 15))
                            Spacer()
                            Text("25 min").font(.system(size: 9)).foregroundColor(.gray)
                        }
                        .padding(12)
                        .background(Color.white)
                        .cornerRadius(16)
                        .shadow(radius: 8)
                        .padding(.horizontal)
                    }
                }
            }
            .frame(width: UIScreen.main.bounds.width)
            .ignoresSafeArea()

            if menuOpen {
                VStack(alignment: .leading, spacing: 24) {
                    Text("Home"); Text("Favorites"); Text("Shopping list"); Text("Settings")
                }
                .padding(40)
                .frame(maxHeight: .infinity)
                .background(Color.white)
            }

            Button { } label: { Image(systemName: "plus").font(.title) }
                .frame(width: 56, height: 56)
                .background(Color(red: 1.0, green: 0.42, blue: 0.21))
                .clipShape(Circle())
                .foregroundColor(.white)
                .position(x: UIScreen.main.bounds.width - 50, y: UIScreen.main.bounds.height - 120)

            if showToast {
                Text("Added to favorites").padding().background(.black).foregroundColor(.white).cornerRadius(20)
            }
        }
        .onAppear {
            UNUserNotificationCenter.current().requestAuthorization(options: [.alert, .sound]) { _, _ in }
        }
    }

    func toggle(_ recipe: String) {
        if favorites.contains(recipe) { favorites.remove(recipe) } else { favorites.insert(recipe) }
        showToast = true
    }
}

struct RecipeDetail: View {
    let recipe: String
    @Environment(\.dismiss) private var dismiss
    var body: some View {
        VStack {
            HStack {
                Button("< Back") { dismiss() }.font(.system(size: 14))
                Spacer()
            }
            Text(recipe).font(.system(size: 30, weight: .bold))
            Spacer()
        }
        .navigationBarBackButtonHidden(true)
    }
}
