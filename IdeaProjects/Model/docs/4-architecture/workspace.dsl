workspace "FitSession" "Gym session scheduling and booking system for members and coaches." {

    model {
        member = person "Member" "Browses sessions, books spots, and cancels bookings"
        coach = person "Coach" "Publishes sessions and manages schedule"

        fitSession = softwareSystem "FitSession" "Manages gym sessions, seat availability, and bookings" {
            webApp = container "Web App" "User interface for members and coaches in the browser" "HTML, JavaScript" "Browser"
            api = container "API" "Business rules, booking validation, state transitions, and REST endpoints" "Python"
            database = container "Database" "Stores members, coaches, sessions, bookings, and outbox notifications" "SQLite" "Database"
        }

        notificationService = softwareSystem "Notification Service" "Delivers booking and cancellation notifications to users" "External"

        member -> webApp "Browses sessions and books with"
        coach -> webApp "Publishes sessions and manages schedule with"
        webApp -> api "Calls" "JSON/HTTP"
        api -> database "Reads and writes" "SQL"
        api -> notificationService "Sends notifications through" "HTTPS/Webhook"
    }

    views {
        systemContext fitSession "context" {
            include *
            autolayout tb
        }

        container fitSession "containers" {
            include *
            autolayout tb
        }

        styles {
            element "Person" {
                shape Person
                background #08427b
                color #ffffff
            }
            element "Software System" {
                background #1168bd
                color #ffffff
            }
            element "External" {
                background #999999
                color #ffffff
            }
            element "Container" {
                background #438dd5
                color #ffffff
            }
            element "Browser" {
                shape WebBrowser
            }
            element "Database" {
                shape Cylinder
            }
        }
    }

}