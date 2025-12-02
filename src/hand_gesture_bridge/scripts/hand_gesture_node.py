#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
hand_gesture_node.py
--------------------
Bridge between the hand_gesture_detection (MediaPipe-based)
and ROS: publishes recognized gesture names on /hand_gesture.
"""
import sys
import os

# === 🔧 Fix: aggiungi ROS Python path prima di importare rospy ===
ros_path = "/opt/ros/noetic/lib/python3/dist-packages"
if ros_path not in sys.path:
    sys.path.append(ros_path)


import rospy
from std_msgs.msg import String
import cv2
import sys
import os
import time

# ===== IMPORT DEL CODICE ESTERNO =====
repo_path = os.path.expanduser("/home/srd/hand_gesture_ws/src/hand_gesture_detection")
if repo_path not in sys.path:
    sys.path.append(repo_path)

from gesture import GestureDetector

def main():
    rospy.init_node("hand_gesture_node")
    pub = rospy.Publisher("/user_gesture", String, queue_size=10)

    # Inizializza camera e detector
    cap = cv2.VideoCapture(5, cv2.CAP_V4L2)
    cap.set(3, 1280)
    cap.set(4, 720)

    detector = GestureDetector(max_num_hands=1)
    rate = rospy.Rate(10)
    rospy.loginfo("🖐️ Hand gesture ROS node started — press 'q' in window to quit")

    try:
        while not rospy.is_shutdown():
            ret, frame = cap.read()
            if not ret:
                rospy.logwarn("Camera frame not received.")
                continue

            frame = cv2.flip(frame, 1)
            gesture_name = detector.detect_gesture(frame, mode='single')

            if gesture_name:
                rospy.loginfo(f"Recognized gesture: {gesture_name}")
                pub.publish(gesture_name)

            cv2.imshow("Hand Gesture Recognition", frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

            rate.sleep()

    except rospy.ROSInterruptException:
        pass
    finally:
        cap.release()
        cv2.destroyAllWindows()
        rospy.loginfo("Hand gesture node terminated.")

if __name__ == "__main__":
    main()
