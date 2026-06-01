from bisection_gui import BisectionWindow


def main():
    app = BisectionWindow.create_app()
    window = BisectionWindow()
    window.show()
    app.exec()


if __name__ == "__main__":
    main()

