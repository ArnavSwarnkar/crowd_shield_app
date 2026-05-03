import 'package:flutter/material.dart';
// import 'package:web_socket_channel/web_socket_channel.dart';
import 'package:vibration/vibration.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'dart:async';
import 'dart:convert';
import 'package:intl/intl.dart';
import 'package:socket_io_client/socket_io_client.dart' as IO;

void main() {
  runApp(const MyApp());
}

class MyApp extends StatelessWidget {
  const MyApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Stampede Alert System',
      theme: ThemeData(
        colorScheme: ColorScheme.fromSeed(seedColor: Colors.red),
        useMaterial3: true,
      ),
      home: const HomePage(),
    );
  }
}

class HomePage extends StatefulWidget {
  const HomePage({super.key});

  @override
  State<HomePage> createState() => _HomePageState();
}

class _HomePageState extends State<HomePage> {
  late IO.Socket socket; 
  String _connectionStatus = 'Disconnected';
  Color _statusColor = Colors.red;
  List<AlertMessage> _alerts = [];
  String _serverUrl = 'http://192.168.0.104:5000';
  bool _isConnecting = false;
  DateTime? _lastAlertTime;

  @override
  void initState() {
    super.initState();
    _initializeApp();
  }

  Future<void> _initializeApp() async {
    await _loadServerUrl();
    print('Starting app with WebSocket URL: $_serverUrl');
    _connectToServer();
  }

  Future<void> _loadServerUrl() async {
    final prefs = await SharedPreferences.getInstance();
    final savedUrl = prefs.getString('server_url');

    if (savedUrl != null) {
      final normalizedUrl = _normalizeWebSocketUrl(savedUrl);
      if (!_isValidWebSocketUrl(normalizedUrl)) {
        await prefs.remove('server_url');
        print('Cleared invalid WebSocket URL: $savedUrl');
        return;
      }
      if (normalizedUrl != savedUrl) {
        await prefs.setString('server_url', normalizedUrl);
        print('Normalized saved WebSocket URL: $normalizedUrl');
      }
      setState(() {
        _serverUrl = normalizedUrl;
      });
    }
  }

  Future<void> _saveServerUrl(String url) async {
    final prefs = await SharedPreferences.getInstance();
    final normalizedUrl = _normalizeWebSocketUrl(url);
    if (_isValidWebSocketUrl(normalizedUrl)) {
      await prefs.setString('server_url', normalizedUrl);
      // Keep stored value normalized so invalid schemes do not persist.
      if (mounted) {
        setState(() {
          _serverUrl = normalizedUrl;
        });
      }
    } else {
      await prefs.remove('server_url');
      print('Removed invalid saved WebSocket URL: $url');
    }
  }

  String _normalizeWebSocketUrl(String url) {
    final raw = url.trim();
    if (raw.isEmpty) return '';

    // Remove trailing fragment markers and whitespace.
    var cleaned = raw;
    if (cleaned.endsWith('#')) {
      cleaned = cleaned.substring(0, cleaned.length - 1).trim();
    }

    Uri? uri;
    try {
      uri = Uri.parse(cleaned);
    } catch (_) {
      uri = null;
    }

    if (uri == null || uri.scheme.isEmpty) {
      // Allow users to enter bare host:port/path values.
      cleaned = 'ws://$cleaned';
      uri = Uri.tryParse(cleaned);
    }

    if (uri != null) {
      final scheme = uri.scheme.toLowerCase();
      if (scheme == 'http' || scheme == 'https') {
        final wsScheme = scheme == 'http' ? 'ws' : 'wss';
        uri = uri.replace(scheme: wsScheme, fragment: '');
      } else {
        uri = uri.replace(fragment: '');
      }
      if (uri.host.isEmpty && uri.path.isNotEmpty) {
        // If parsing produced a path-only URI like '192.168.0.104:5000/ws', rebuild it.
        return 'ws://$cleaned';
      }
      return uri.toString();
    }

    return cleaned;
  }

  bool _isValidWebSocketUrl(String url) {
    try {
      final uri = Uri.parse(url);
      return uri.scheme == 'ws' || uri.scheme == 'wss';
    } catch (e) {
      return false;
    }
  }

void _connectToServer() {
  setState(() {
    _connectionStatus = 'Connecting...';
    _statusColor = Colors.orange;
  });

  socket = IO.io(
    'http://192.168.0.104:5000',
    IO.OptionBuilder()
        .setTransports(['websocket'])
        .disableAutoConnect()
        .build(),
  );

  socket.connect();

  socket.onConnect((_) {
    print("Connected to server");
    setState(() {
      _connectionStatus = 'Connected';
      _statusColor = Colors.green;
    });
  });

  socket.onDisconnect((_) {
    setState(() {
      _connectionStatus = 'Disconnected';
      _statusColor = Colors.red;
    });
  });

  socket.on('alert', (data) {
    _handleSocketAlert(data);
  });
}

  void _handleMessage(dynamic message) async {
    try {
      final data = jsonDecode(message);
      
      // Throttle alerts to prevent ANR from rapid messages
      final now = DateTime.now();
      if (_lastAlertTime != null && now.difference(_lastAlertTime!).inSeconds < 1) {
        return; // Skip if less than 1 second since last alert
      }
      _lastAlertTime = now;
      
      // Trigger vibration pattern (non-blocking)
      _vibrateAlert();
      
      final alert = AlertMessage(
        risk_level: data['risk_level'] ?? 'HIGH',
        message: data['message'] ?? 'Stampede risk detected!',
        timestamp: DateTime.now(),
        duration: data['duration'] ?? 'unknown',
      );

      setState(() {
        _alerts.insert(0, alert);
        // Keep only last 50 alerts
        if (_alerts.length > 50) {
          _alerts.removeLast();
        }
      });

      // Show snackbar notification
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text(alert.message),
            backgroundColor: Colors.red,
            duration: const Duration(seconds: 5),
          ),
        );
      }

      print('Alert received: ${alert.message}');
    } catch (e) {
      print('Error parsing message: $e');
    }
  }

  Future<void> _vibrateAlert() async {
    final hasVibrator = await Vibration.hasVibrator();
    if (hasVibrator != null && hasVibrator) {
      // Vibration pattern: [delay, vibrate, delay, vibrate, ...]
      // 3 short vibrations
      await Vibration.vibrate(
        pattern: [0, 200, 100, 200, 100, 200],
        intensities: [0, 255, 0, 255, 0, 255],
      );
    }
  }

  void _disconnect() {
    socket.dispose();
    setState(() {
      _connectionStatus = 'Disconnected';
      _statusColor = Colors.red;
    });
  }

  void _handleSocketAlert(dynamic data) async {
    await _vibrateAlert();

    final alert = AlertMessage(
      risk_level: data['risk_level'] ?? 'HIGH',
      message: data['message'] ?? 'Stampede risk detected!',
      timestamp: DateTime.now(),
      duration: data['duration'] ?? 'unknown',
    );

    setState(() {
      _alerts.insert(0, alert);
    });
  }

  void _showServerSettings() {
    final controller = TextEditingController(text: _serverUrl);
    
    showDialog(
      context: context,
      builder: (context) => AlertDialog(
        title: const Text('Server Settings'),
        content: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            TextField(
              controller: controller,
              decoration: const InputDecoration(
                labelText: 'WebSocket URL',
                hintText: 'http://192.168.0.104:5000',
              ),
              maxLines: 2,
            ),
            const SizedBox(height: 16),
            const Text(
              'Example: ws://192.168.1.100:5000/ws',
              style: TextStyle(fontSize: 12, color: Colors.grey),
            ),
          ],
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context),
            child: const Text('Cancel'),
          ),
          TextButton(
            onPressed: () async {
              final rawUrl = controller.text;
              final newUrl = _normalizeWebSocketUrl(rawUrl);
              if (newUrl.isEmpty) {
                ScaffoldMessenger.of(context).showSnackBar(
                  const SnackBar(content: Text('URL cannot be empty')),
                );
                return;
              }

              if (!_isValidWebSocketUrl(newUrl)) {
                ScaffoldMessenger.of(context).showSnackBar(
                  const SnackBar(
                    content: Text('URL must start with ws:// or wss://'),
                    backgroundColor: Colors.red,
                  ),
                );
                return;
              }

              // Save asynchronously without blocking UI
              await _saveServerUrl(newUrl);

              if (mounted) {
                setState(() {
                  _serverUrl = newUrl;
                });
                _disconnect();
                Navigator.pop(context);
                // Reconnect after dialog closes
                await Future.delayed(const Duration(milliseconds: 500));
                _connectToServer();
              }
            },
            child: const Text('Save'),
          ),
        ],
      ),
    );
  }

  @override
  void dispose() {
    _disconnect();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Stampede Alert System'),
        elevation: 0,
        actions: [
          IconButton(
            icon: const Icon(Icons.settings),
            onPressed: _showServerSettings,
          ),
        ],
      ),
      body: Column(
        children: [
          // Connection Status Section
          Container(
            color: _statusColor,
            padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
            child: Row(
              children: [
                Container(
                  width: 12,
                  height: 12,
                  decoration: BoxDecoration(
                    shape: BoxShape.circle,
                    color: _connectionStatus == 'Connected'
                        ? Colors.green
                        : Colors.red,
                  ),
                ),
                const SizedBox(width: 12),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        _connectionStatus,
                        style: const TextStyle(
                          color: Colors.white,
                          fontWeight: FontWeight.bold,
                          fontSize: 16,
                        ),
                      ),
                      Text(
                        _serverUrl,
                        style: const TextStyle(
                          color: Colors.white70,
                          fontSize: 12,
                        ),
                        overflow: TextOverflow.ellipsis,
                      ),
                    ],
                  ),
                ),
                if (_connectionStatus != 'Connected')
                  SizedBox(
                    width: 20,
                    height: 20,
                    child: CircularProgressIndicator(
                      strokeWidth: 2,
                      valueColor: AlwaysStoppedAnimation<Color>(
                        Colors.white.withOpacity(0.7),
                      ),
                    ),
                  ),
              ],
            ),
          ),
          // Alerts List
          Expanded(
            child: _alerts.isEmpty
                ? Center(
                    child: Column(
                      mainAxisAlignment: MainAxisAlignment.center,
                      children: [
                        Icon(
                          Icons.check_circle_outline,
                          size: 64,
                          color: Colors.green.withOpacity(0.3),
                        ),
                        const SizedBox(height: 16),
                        Text(
                          'No alerts yet',
                          style: TextStyle(
                            fontSize: 18,
                            color: Colors.grey[600],
                          ),
                        ),
                        const SizedBox(height: 8),
                        Text(
                          'Waiting for stampede alerts...',
                          style: TextStyle(
                            fontSize: 14,
                            color: Colors.grey[400],
                          ),
                        ),
                      ],
                    ),
                  )
                : ListView.builder(
                    itemCount: _alerts.length,
                    itemBuilder: (context, index) {
                      final alert = _alerts[index];
                      return AlertCard(alert: alert);
                    },
                  ),
          ),
        ],
      ),
    );
  }
}

class AlertMessage {
  final String risk_level;
  final String message;
  final DateTime timestamp;
  final String duration;

  AlertMessage({
    required this.risk_level,
    required this.message,
    required this.timestamp,
    required this.duration,
  });
}

class AlertCard extends StatefulWidget {
  final AlertMessage alert;

  const AlertCard({super.key, required this.alert});

  @override
  State<AlertCard> createState() => _AlertCardState();
}

class _AlertCardState extends State<AlertCard>
    with SingleTickerProviderStateMixin {
  late AnimationController _animationController;
  late Animation<double> _scaleAnimation;

  @override
  void initState() {
    super.initState();
    _animationController = AnimationController(
      duration: const Duration(milliseconds: 600),
      vsync: this,
    );

    _scaleAnimation = Tween<double>(begin: 0.0, end: 1.0).animate(
      CurvedAnimation(parent: _animationController, curve: Curves.easeOut),
    );

    _animationController.forward();
  }

  @override
  void dispose() {
    _animationController.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return ScaleTransition(
      scale: _scaleAnimation,
      child: Padding(
        padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 8),
        child: Card(
          elevation: 4,
          color: Colors.red[50],
          child: Container(
            decoration: BoxDecoration(
              border: Border.all(color: Colors.red[300]!, width: 2),
              borderRadius: BorderRadius.circular(8),
            ),
            padding: const EdgeInsets.all(16),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Row(
                  children: [
                    Container(
                      padding: const EdgeInsets.symmetric(
                        horizontal: 12,
                        vertical: 6,
                      ),
                      decoration: BoxDecoration(
                        color: Colors.red,
                        borderRadius: BorderRadius.circular(20),
                      ),
                      child: Text(
                        widget.alert.risk_level,
                        style: const TextStyle(
                          color: Colors.white,
                          fontWeight: FontWeight.bold,
                          fontSize: 12,
                        ),
                      ),
                    ),
                    const SizedBox(width: 8),
                    Expanded(
                      child: Text(
                        'Risk Duration: ${widget.alert.duration}',
                        style: TextStyle(
                          color: Colors.grey[700],
                          fontSize: 12,
                        ),
                        overflow: TextOverflow.ellipsis,
                      ),
                    ),
                  ],
                ),
                const SizedBox(height: 12),
                Text(
                  widget.alert.message,
                  style: const TextStyle(
                    color: Colors.black87,
                    fontSize: 16,
                    fontWeight: FontWeight.w500,
                  ),
                ),
                const SizedBox(height: 8),
                Text(
                  DateFormat('HH:mm:ss').format(widget.alert.timestamp),
                  style: TextStyle(
                    color: Colors.grey[500],
                    fontSize: 12,
                  ),
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }
}
