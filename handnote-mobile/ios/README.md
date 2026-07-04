# This file contains instructions and information specific to the iOS build process.

## HandNote iOS Build Instructions

To build and run the HandNote application on iOS, follow these steps:

1. **Prerequisites**:
   - Ensure you have a Mac with Xcode installed.
   - Install Python 3 and pip if you haven't already.

2. **Install Dependencies**:
   - Use `pip` to install the required dependencies listed in `requirements.txt`:
     ```
     pip install -r ../requirements.txt
     ```

3. **Build the Application**:
   - Navigate to the project directory:
     ```
     cd ../..
     ```
   - Use Buildozer to build the iOS package:
     ```
     buildozer -v ios debug
     ```

4. **Deploy to Device**:
   - Connect your iOS device to your Mac.
   - Use the following command to deploy the app to your device:
     ```
     buildozer ios deploy run
     ```

5. **Testing**:
   - Once deployed, you can test the application on your device. Make sure to check for any issues in the console output.

6. **Additional Notes**:
   - Ensure that your Apple Developer account is set up correctly for code signing.
   - You may need to adjust settings in `buildozer.spec` for specific configurations related to your app.

For further assistance, refer to the official Kivy documentation and the Buildozer documentation.