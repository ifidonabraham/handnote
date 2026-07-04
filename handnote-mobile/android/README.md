# This file contains instructions and information specific to the Android build process.

## HandNote Mobile - Android Build Instructions

This document provides instructions for building the HandNote mobile application for Android using Buildozer.

### Prerequisites

1. **Install Python**: Ensure you have Python 3.6 or higher installed on your system.
2. **Install Buildozer**: You can install Buildozer using pip:
   ```
   pip install buildozer
   ```
3. **Install Dependencies**: Make sure you have the necessary dependencies for your operating system. Refer to the Buildozer documentation for detailed instructions.

### Building the Application

1. **Navigate to the Project Directory**:
   Open a terminal and navigate to the `handnote-mobile` directory:
   ```
   cd path/to/handnote-mobile
   ```

2. **Configure Buildozer**:
   Run the following command to initialize the Buildozer configuration:
   ```
   buildozer init
   ```
   This will create a `buildozer.spec` file in your project directory.

3. **Edit buildozer.spec**:
   Open the `buildozer.spec` file and configure the following settings:
   - `package.name`: Set the name of your application.
   - `package.domain`: Set your domain (e.g., `org.example`).
   - `requirements`: Ensure all required libraries are listed (e.g., `kivy`).

4. **Build the APK**:
   To build the APK, run:
   ```
   buildozer -v android debug
   ```
   This command will compile the application and generate an APK file in the `bin` directory.

5. **Deploy to Device** (Optional):
   If you want to deploy the application directly to a connected Android device, use:
   ```
   buildozer android deploy run
   ```

### Troubleshooting

- If you encounter issues during the build process, check the terminal output for error messages.
- Ensure that all dependencies are correctly installed and configured.

### Additional Resources

- [Buildozer Documentation](https://buildozer.readthedocs.io/en/latest/)
- [Kivy Documentation](https://kivy.org/doc/stable/)

For any further questions or issues, please refer to the community forums or the project's GitHub repository.