#HRI, Halt companion, 3003ICT Programming For Robotics, s5399103

import math
class Config:
  
#dictionary for FSM state names, joint limits, timing thresholds, gesture values, camera red marker detection, and console log messsage.

   

#fsm state names
    IDLE = "IDLE"
    MONITORING = "MONITORING"
    GENTLE_REMINDER = "GENTLE_REMINDER"
    ESCALATED_REMINDER = "ESCALATED_REMINDER"
    ACKNOWLEDGED = "ACKNOWLEDGED"
    QUIET_MODE = "QUIET_MODE"
    FAIL_SAFE = "FAIL_SAFE"

    VALID_STATES = (
        IDLE,
        MONITORING,
        GENTLE_REMINDER,
        ESCALATED_REMINDER,
        ACKNOWLEDGED,
        QUIET_MODE,
        FAIL_SAFE,
    )


#timing thresholds for default baheviour, adaptive timing, state/ gesture duration
    GENTLE_THRESHOLD_DEFAULT = 10.0
    ESCALATION_THRESHOLD_DEFAULT = 8.0
    QUIET_DURATION_DEFAULT = 15.0
    GENTLE_MIN = 5.0
    GENTLE_MAX = 20.0
    ESCALATION_MIN = 4.0
    ADAPTIVE_STEP = 1.0
    ACKNOWLEDGED_GESTURE_DURATION = 2.0
    ESCALATED_TIMEOUT = 12.0


#console logging for internal system messages to see when state changes are made
    DEBUG_LOGS = True


#joint limits used for mechanical safety to protect motors 
    JOINT_LIMITS = {
        "HeadYaw": (-2.0857, 2.0857),
        "HeadPitch": (-0.6720, 0.5149),
        "RShoulderPitch": (-2.0857, 2.0857),
        "RShoulderRoll": (-1.3265, 0.3142),
        "RElbowYaw": (-2.0857, 2.0857),
        "RElbowRoll": (0.0349, 1.5446),
        "RWristYaw": (-1.8238, 1.8238),
        "LShoulderPitch": (-2.0857, 2.0857),
        "LShoulderRoll": (-0.3142, 1.3265),
        "LElbowYaw": (-2.0857, 2.0857),
        "LElbowRoll": (-1.5446, -0.0349),
    }


#animated waving settings for user reminders, helps movements look more natural to users
#GENTLE_WAVE is for first user interruption, using a small wave
    GENTLE_WAVE = {
        "frequency": 0.45,
        "right_shoulder_pitch": -0.85,
        "right_shoulder_roll": -0.45,
        "right_elbow_yaw": 0.75,
        "right_elbow_roll_base": 0.75,
        "right_elbow_roll_amplitude": 0.10,
        "right_wrist_yaw_amplitude": 0.45,
        "head_yaw": -0.12,
        "head_pitch": -0.08,
    }


#ESCALATED_WAVE is for the escalated state when ignored with a faster noticeable wave
    ESCALATED_WAVE = {
        "frequency": 1.15,
        "secondary_phase_offset": math.pi / 2,
        "right_shoulder_pitch": -1.05,
        "right_shoulder_roll_base": -0.55,
        "right_shoulder_roll_amplitude": 0.10,
        "right_elbow_yaw_base": 0.55,
        "right_elbow_yaw_amplitude": 0.20,
        "right_elbow_roll_base": 0.85,
        "right_elbow_roll_amplitude": 0.20,
        "right_wrist_yaw_amplitude": 0.85,
        "head_yaw_base": -0.12,
        "head_yaw_amplitude": 0.12,
        "head_pitch": -0.08,
    }


#camera presence detection using red maker threshold
    RED_MIN_R = 150
    RED_MAX_G = 100
    RED_MAX_B = 100
    RED_RATIO_THRESHOLD = 0.02
    SAMPLE_STEP = 4
    PRESENCE_LOST_DELAY = 3.0

    INTERACTION_STATES = (
        MONITORING,
        GENTLE_REMINDER,
        ESCALATED_REMINDER,
        ACKNOWLEDGED,
        QUIET_MODE,
    )

    @classmethod
    def log(cls, message):
        if cls.DEBUG_LOGS:
            print(message)