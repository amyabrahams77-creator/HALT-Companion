#HRI, Halt companion, 3003ICT Programming For Robotics, s5399103
#actuation of joint movement for animated movements, implements decision logic into animated gesetures (Act)
import math

from config import Config

#wrapper around NAO motor devices and movement functions
class HaltRobot:
    
#initialise NAO motors, store motor names, set default velocity 
    def __init__(self, robot):
        self.robot = robot
        self._motor_names = {}

        self.head_yaw = self._get_motor("HeadYaw")
        self.head_pitch = self._get_motor("HeadPitch")

        self.r_shoulder_pitch = self._get_motor("RShoulderPitch")
        self.r_shoulder_roll = self._get_motor("RShoulderRoll")
        self.r_elbow_yaw = self._get_motor("RElbowYaw")
        self.r_elbow_roll = self._get_motor("RElbowRoll")
        self.r_wrist_yaw = self._get_motor("RWristYaw")

        self.l_shoulder_pitch = self._get_motor("LShoulderPitch")
        self.l_shoulder_roll = self._get_motor("LShoulderRoll")
        self.l_elbow_yaw = self._get_motor("LElbowYaw")
        self.l_elbow_roll = self._get_motor("LElbowRoll")

        all_motors = [
            self.head_yaw,
            self.head_pitch,
            self.r_shoulder_pitch,
            self.r_shoulder_roll,
            self.r_elbow_yaw,
            self.r_elbow_roll,
            self.r_wrist_yaw,
            self.l_shoulder_pitch,
            self.l_shoulder_roll,
            self.l_elbow_yaw,
            self.l_elbow_roll,
        ]
        for motor in all_motors:
            if motor is not None:
                motor.setVelocity(1.0)


#get motor by name, if not found, print warning. if it exits, store it. error if another fault occures
    def _get_motor(self, name):
        try:
            motor = self.robot.getDevice(name)
            if motor is None:
                print(f"[WARN] Motor not found: {name}")
            else:
                self._motor_names[id(motor)] = name
            return motor
        except Exception as error:
            print(f"[WARN] Error getting motor '{name}': {error}")
            return None


#joint movement safety to stay within NAO physical limit. if outside allowed range, nearest safe value is applied and logged
    def _clamp_angle(self, motor_name, angle):
        limits = Config.JOINT_LIMITS.get(motor_name)
        if limits is None:
            return angle

        min_angle, max_angle = limits
        clamped_angle = min(max(angle, min_angle), max_angle)
        if abs(clamped_angle - angle) > 1e-9:
            Config.log(f"[SAFETY] Clamped {motor_name} from {angle:.3f} to {clamped_angle:.3f}")
        return clamped_angle


#clamp the target angle to correct motor
    def _set(self, motor, angle):
        if motor is not None:
            motor_name = self._motor_names.get(id(motor))
            if motor_name is not None:
                angle = self._clamp_angle(motor_name, angle)
            motor.setPosition(angle)


#combine head joints for one function
    def _set_head(self, yaw, pitch):
        self._set(self.head_yaw, yaw)
        self._set(self.head_pitch, pitch)


#combine right arm joints for one function
    def _set_right_arm(self, shoulder_pitch, shoulder_roll, elbow_yaw, elbow_roll, wrist_yaw):
        self._set(self.r_shoulder_pitch, shoulder_pitch)
        self._set(self.r_shoulder_roll, shoulder_roll)
        self._set(self.r_elbow_yaw, elbow_yaw)
        self._set(self.r_elbow_roll, elbow_roll)
        self._set(self.r_wrist_yaw, wrist_yaw)

#combine left arm joints for one function
    def _set_left_arm(self, shoulder_pitch, shoulder_roll, elbow_yaw, elbow_roll):
        self._set(self.l_shoulder_pitch, shoulder_pitch)
        self._set(self.l_shoulder_roll, shoulder_roll)
        self._set(self.l_elbow_yaw, elbow_yaw)
        self._set(self.l_elbow_roll, elbow_roll)


#neutral left arm posture
    def _set_relaxed_left_arm(self):
        self._set_left_arm(1.4, 0.2, -1.2, -0.2)


#neutral right arm posture
    def _set_neutral_right_arm(self):
        self._set_right_arm(1.4, -0.2, 1.2, 0.4, 0.0)


#IDLE state static rest pose
    def set_idle_pose(self):
        self._set_head(0.0, 0.5)
        self._set_right_arm(1.5, -0.1, 1.2, 0.3, 0.0)
        self._set_left_arm(1.5, 0.1, -1.2, -0.3)


#MONITORING attentive pose
    def set_monitoring_pose(self):
        self._set_head(0.0, 0.0)
        self._set_neutral_right_arm()
        self._set_relaxed_left_arm()

#first reminder wave
    def gentle_wave(self, t):
        settings = Config.GENTLE_WAVE
        frequency = settings["frequency"]
        wave = math.sin(2 * math.pi * frequency * t)

        self._set_right_arm(
            settings["right_shoulder_pitch"],
            settings["right_shoulder_roll"],
            settings["right_elbow_yaw"],
            settings["right_elbow_roll_base"] + settings["right_elbow_roll_amplitude"] * wave,
            settings["right_wrist_yaw_amplitude"] * wave,
        )
        self._set_relaxed_left_arm()
        self._set_head(settings["head_yaw"], settings["head_pitch"])


#escalated wave reminder, increased urgency
    def escalated_wave(self, t):
        settings = Config.ESCALATED_WAVE
        frequency = settings["frequency"]

        wave = math.sin(2 * math.pi * frequency * t)
        secondary_wave = math.sin(2 * math.pi * frequency * t + settings["secondary_phase_offset"])

        self._set_right_arm(
            settings["right_shoulder_pitch"],
            settings["right_shoulder_roll_base"] + settings["right_shoulder_roll_amplitude"] * wave,
            settings["right_elbow_yaw_base"] + settings["right_elbow_yaw_amplitude"] * secondary_wave,
            settings["right_elbow_roll_base"] + settings["right_elbow_roll_amplitude"] * wave,
            settings["right_wrist_yaw_amplitude"] * wave,
        )
        self._set_relaxed_left_arm()
        self._set_head(
            settings["head_yaw_base"] + settings["head_yaw_amplitude"] * wave,
            settings["head_pitch"],
        )


#acknowledged head nod
    def acknowledged_gesture(self, t):
        progress = min(t, Config.ACKNOWLEDGED_GESTURE_DURATION) / Config.ACKNOWLEDGED_GESTURE_DURATION
        nod = 0.2 * math.sin(math.pi * progress)
        self.set_monitoring_pose()
        self._set_head(0.0, nod)


#quiet mode pose
    def set_quiet_pose(self):
        self._set_head(0.0, 0.1)
        self._set_right_arm(0.5, -0.1, 0.5, 1.2, 0.0)
        self._set_left_arm(0.5, 0.1, -0.5, -1.2)
   
   
#fail-safe pose
    def set_fail_safe_pose(self):
        self._set_head(0.0, 0.0)
        self._set_neutral_right_arm()
        self._set_relaxed_left_arm()