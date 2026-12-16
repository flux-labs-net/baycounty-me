import XCTest

/// Verifies the Civic Ledger 3-pill floating dock, Place Switcher sheet, Ask tab, and 4-chapter Explore flow.
final class HomeTileTests: XCTestCase {
    let chips: [(label: String, title: String)] = [
        ("Things to do", "Events"),
        ("Beaches", "Beaches"),
        ("Parks and trails", "Parks"),
        ("Schools", "Schools"),
        ("Storms and alerts", "Emergencies"),
    ]

    func testExploreChapterChipsOpenTheirScreens() {
        let app = XCUIApplication()
        app.launchArguments += ["-setupSeen", "YES"]
        app.launch()
        let exploreDock = app.buttons["dock-explore"]
        XCTAssertTrue(exploreDock.waitForExistence(timeout: 8))
        exploreDock.tap()
        XCTAssertTrue(app.staticTexts["Explore Bay County"].waitForExistence(timeout: 8))
        for c in chips {
            let button = app.buttons.matching(NSPredicate(format: "label CONTAINS %@", c.label)).firstMatch
            var tries = 0
            while !(button.exists && button.isHittable) && tries < 8 { app.swipeUp(); tries += 1 }
            XCTAssertTrue(button.isHittable, "Chip \(c.label) not found")
            button.tap()
            XCTAssertTrue(app.navigationBars[c.title].waitForExistence(timeout: 8),
                          "\(c.label) should open \(c.title)")
            app.navigationBars.buttons.element(boundBy: 0).tap()
            XCTAssertTrue(app.staticTexts["Explore Bay County"].waitForExistence(timeout: 5), "Back from \(c.title) should land on Explore Bay County")
        }
    }

    func testPlaceSwitcherAndAskDock() {
        let app = XCUIApplication()
        app.launchArguments += ["-setupSeen", "YES"]
        app.launch()
        XCTAssertTrue(app.buttons["dock-home"].waitForExistence(timeout: 8))
        XCTAssertTrue(app.buttons["dock-ask"].exists)
        XCTAssertTrue(app.buttons["dock-explore"].exists)

        let switcher = app.buttons["placeSwitcherButton"]
        XCTAssertTrue(switcher.waitForExistence(timeout: 8))
        switcher.tap()
        XCTAssertTrue(app.staticTexts["Switch Place"].waitForExistence(timeout: 5))
        app.buttons["Close place switcher"].tap()

        app.buttons["dock-ask"].tap()
        XCTAssertTrue(app.navigationBars["Ask or search"].waitForExistence(timeout: 5))
    }
}
