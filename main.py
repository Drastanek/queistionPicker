"""
Question Picker - Application for selecting and rating exam questions
"""
from core.app_manager import ApplicationManager


def main():
    """Main application entry point"""
    app_manager = ApplicationManager()
    app_manager.run()


if __name__ == "__main__":
    main()
