
import cv2

# Access the default webcam
camera = cv2.VideoCapture(0)

# Check camera availability
if not camera.isOpened():
    print("Camera could not be opened!")

else:
    print("Camera opened successfully!")

    while True:

        # Capture a frame
        ret, frame = camera.read()

        print(frame.shape)

        if not ret:
            print("Unable to capture frame")
            break

        # Display camera feed
        cv2.imshow("ECHO VISION - Camera", frame)

        # Press Q to close
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

# Release camera
camera.release()

# Close windows
cv2.destroyAllWindows()
