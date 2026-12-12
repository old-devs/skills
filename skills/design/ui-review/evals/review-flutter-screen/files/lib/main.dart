import 'package:flutter/material.dart';

// "Fitly": workout log. Ships to iPhone first (iOS 17+), Android later.
void main() => runApp(const FitlyApp());

class FitlyApp extends StatelessWidget {
  const FitlyApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Fitly',
      theme: ThemeData(primarySwatch: Colors.deepPurple, fontFamily: 'Roboto'),
      builder: (context, child) => MediaQuery(
        data: MediaQuery.of(context).copyWith(textScaler: TextScaler.noScaling),
        child: child!,
      ),
      home: const WorkoutsPage(),
    );
  }
}

class WorkoutsPage extends StatefulWidget {
  const WorkoutsPage({super.key});
  @override
  State<WorkoutsPage> createState() => _WorkoutsPageState();
}

class _WorkoutsPageState extends State<WorkoutsPage> {
  final workouts = <String>['Morning run', 'Leg day', 'Yoga'];
  bool reminders = false;

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('WORKOUTS'), backgroundColor: Colors.deepPurple),
      drawer: Drawer(
        child: ListView(children: const [
          ListTile(title: Text('Workouts')),
          ListTile(title: Text('Stats')),
          ListTile(title: Text('Settings')),
        ]),
      ),
      body: ListView.builder(
        itemCount: workouts.length,
        itemBuilder: (context, i) => Card(
          elevation: 8,
          child: ListTile(
            title: Text(workouts[i], style: const TextStyle(fontSize: 15)),
            trailing: IconButton(
              iconSize: 16,
              icon: const Icon(Icons.delete),
              onPressed: () {
                setState(() => workouts.removeAt(i));
                ScaffoldMessenger.of(context)
                    .showSnackBar(const SnackBar(content: Text('Workout deleted')));
              },
            ),
          ),
        ),
      ),
      bottomNavigationBar: Row(children: [
        Checkbox(value: reminders, onChanged: (v) => setState(() => reminders = v!)),
        const Text('Daily reminders', style: TextStyle(fontSize: 10)),
      ]),
      floatingActionButton: FloatingActionButton(
        onPressed: () => showDialog(
          context: context,
          builder: (_) => const AlertDialog(title: Text('New workout'), content: TextField()),
        ),
        child: const Icon(Icons.add),
      ),
    );
  }
}
