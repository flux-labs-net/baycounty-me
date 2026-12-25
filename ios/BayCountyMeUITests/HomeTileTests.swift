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
            let button = findExploreChip(c.label, in: app)
            guard button.exists && button.isHittable else {
                XCTFail("Chip \(c.label) not found")
                return
            }
            button.tap()
            XCTAssertTrue(app.navigationBars[c.title].waitForExistence(timeout: 8),
                          "\(c.label) should open \(c.title)")
            app.navigationBars.buttons.element(boundBy: 0).tap()
            XCTAssertTrue(app.staticTexts["Explore Bay County"].waitForExistence(timeout: 5), "Back from \(c.title) should land on Explore Bay County")
        }
    }

    private func findExploreChip(_ label: String, in app: XCUIApplication) -> XCUIElement {
        // Returning from a destination can preserve the Explore scroll position.
        let header = app.staticTexts["Explore Bay County"]
        for _ in 0..<8 {
            if header.exists && header.isHittable { break }
            app.swipeDown()
        }

        let chip = app.buttons.matching(NSPredicate(format: "label CONTAINS %@", label)).firstMatch
        for _ in 0..<8 {
            if chip.exists && chip.isHittable { break }
            app.swipeUp()
        }
        return chip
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
