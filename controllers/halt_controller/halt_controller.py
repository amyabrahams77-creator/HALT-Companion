#HRI, Halt companion, 3003ICT Programming For Robotics, s5399103
#go to module and make it active here
from controller import Robot

#for states, timing
from config import Config

#actuation of joint movement for animated movements, implements decision logic (Act)
from halt_robot import HaltRobot

#user detection through red mark camera (sense)
from presence_detector import PresenceDetector

#decision logic on for what actions to perform based on input sensor data and update timer (Think)
from halt_fsm import HaltFSM


#sequence of operations when when simulation is updated:
#HaltFSM.handle_keyboard() - manual override
#PresenceDetector.update() - understanding that user is present
#HaltFSM.update() - decision logic

#start HALT, build components, start up info, enter initial state, run control loop 
def main():
    robot = Robot()
    timestep = int(robot.getBasicTimeStep())

    halt_robot = HaltRobot(robot)
    presence = PresenceDetector(robot, timestep)
    fsm = HaltFSM(robot, timestep, halt_robot, presence)

    print("=" * 60)
    print(" HALT Controller started")
    print(
        f" Thresholds — gentle: {Config.GENTLE_THRESHOLD_DEFAULT}s | "
        f"escalation: {Config.ESCALATION_THRESHOLD_DEFAULT}s | "
        f"quiet: {Config.QUIET_DURATION_DEFAULT}s"
    )
    print(" Keys: P=toggle manual presence mode")
    print("       O=toggle manual present/absent while manual mode is active")
    print("       1=snooze  2=acknowledge  3=quiet  E=fault  R=reset")
    print("=" * 60)

    fsm.enter_state(Config.IDLE)

    while robot.step(timestep) != -1:
        fsm.handle_keyboard()
        presence.update()
        fsm.update()


if __name__ == "__main__":
    main()