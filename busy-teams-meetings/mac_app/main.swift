import Foundation
import UserNotifications

guard CommandLine.arguments.count == 3 else { exit(0) }

let content = UNMutableNotificationContent()
content.title = CommandLine.arguments[1]
content.body = CommandLine.arguments[2]

let center = UNUserNotificationCenter.current()
center.requestAuthorization(options: [.alert]) { allowed, error in
    guard allowed else {
        FileHandle.standardError.write(Data("not allowed: \(String(describing: error))\n".utf8))
        exit(1)
    }
    let request = UNNotificationRequest(identifier: UUID().uuidString, content: content, trigger: nil)
    center.add(request) { error in exit(error == nil ? 0 : 1) }
}
RunLoop.main.run()
