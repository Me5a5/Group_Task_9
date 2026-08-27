import cv2
import os

# Collect OPEN PALM
cap = cv2.VideoCapture(0)
os.makedirs('my_dataset/open_palm', exist_ok=True)
count = 0

print("OPEN PALM - Press SPACE to capture, ESC to quit")

while True:
    ret, frame = cap.read()
    frame = cv2.flip(frame, 1)
    
    cv2.putText(frame, "PALM - SPACE to capture", (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (0,255,0), 2)
    cv2.putText(frame, f"Images: {count}", (10, 70),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255,255,0), 2)
    
    cv2.imshow('Collect Dataset', frame)
    
    key = cv2.waitKey(1)
    if key == 27: break
    elif key == 32:
        cv2.imwrite(f'my_dataset/open_palm/open_palm_{count:04d}.jpg', frame)
        count += 1
        print(f"Captured: {count}")

cap.release()
cv2.destroyAllWindows()



print("DATASET COLLECTION COMPLETE!")