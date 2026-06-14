#HRI, Halt companion, 3003ICT Programming For Robotics, s5399103
#decision logic on what transitions to make based on sensor input data. updates to activity timer. safety logic (Think)
from config import Config



class HaltFSM:
   
#initial state before any decison is made 
    def __init__(self, robot, timestep, halt_robot, presence):
        self.robot = robot
        self.halt_robot = halt_robot
        self.presence = presence

        self.keyboard = self.robot.getKeyboard()
        self.keyboard.enable(timestep)

        self.current_state = Config.IDLE
        self.state_start_time = 0.0
        self.gesture_phase_start = 0.0
        self.gentle_threshold = Config.GENTLE_THRESHOLD_DEFAULT
        self.escalation_threshold = Config.ESCALATION_THRESHOLD_DEFAULT
        self.quiet_duration = Config.QUIET_DURATION_DEFAULT
        self.pending_claps = 0


#remain in static position when transitioning into a non animated state such as IDLE,monitoring, fail-safe when fault occurs, and quiet mode
    def _apply_static_pose(self, state):
        if state == Config.IDLE:
            self.halt_robot.set_idle_pose()
        elif state == Config.FAIL_SAFE:
            self.halt_robot.set_fail_safe_pose()
        elif state == Config.MONITORING:
            self.halt_robot.set_monitoring_pose()
        elif state == Config.QUIET_MODE:
            self.halt_robot.set_quiet_pose()


#state transitions by switching fsm to new state, validate state transition (fail-safe), log state transition, update activity timer, fsm state change, apply correct animated gesture or static position 
    def enter_state(self, new_state):
        if new_state not in Config.VALID_STATES:
            Config.log(f"[FAIL_SAFE] Invalid transition requested: {new_state}")
            new_state = Config.FAIL_SAFE

        now = self.robot.getTime()
        Config.log(f"[FSM] {self.current_state} → {new_state}  (t={now:.1f}s)")
        self.current_state = new_state
        self.state_start_time = now
        self.gesture_phase_start = now
        self._apply_static_pose(new_state)


#adaptive logic to learn from user behaviour. extends wait time if user responds quickly. if first reminder is ignored, the escalated gesture is used sooner.
    def update_adaptive_logic(self, response_type):
        if response_type == "quick":
            self.gentle_threshold = min(
                self.gentle_threshold + Config.ADAPTIVE_STEP,
                Config.GENTLE_MAX,
            )
            Config.log(
                f"[ADAPT] Quick response — gentle_threshold increased to {self.gentle_threshold:.1f}s"
            )

        elif response_type == "escalated":
            self.escalation_threshold = max(
                self.escalation_threshold - Config.ADAPTIVE_STEP,
                Config.ESCALATION_MIN,
            )
            Config.log(
                f"[ADAPT] Escalation needed — escalation_threshold decreased to {self.escalation_threshold:.1f}s"
            )


#manual input from keyboard to replicate user input within webots
#get key and convert key to character. P= toggle manual presence. O= toggle user present or absent. 1= 1 clap, snooze. 2= 2 clap, user acknowledge halt. 3= 3 clap, quiet mode. E= fail-safe. R= reset when halt is in fail-safe
    def handle_keyboard(self):
        key = self.keyboard.getKey()
        while key != -1:
            char = chr(key).upper() if 0 < key < 128 else None

            if char == "P":
                self.presence.toggle_manual_mode()

            elif char == "O":
                self.presence.toggle_manual_presence()

            elif char == "1":
                self.pending_claps = 1
                Config.log("[INPUT] 1 clap detected (snooze)")

            elif char == "2":
                self.pending_claps = 2
                Config.log("[INPUT] 2 claps detected (acknowledge)")

            elif char == "3":
                self.pending_claps = 3
                Config.log("[INPUT] 3 claps detected (quiet mode)")

            elif char == "E":
                Config.log("[INPUT] Sensor fault simulated — entering FAIL_SAFE")
                self.enter_state(Config.FAIL_SAFE)

            elif char == "R":
                if self.current_state == Config.FAIL_SAFE:
                    Config.log("[INPUT] Reset from FAIL_SAFE → IDLE")
                    self.enter_state(Config.IDLE)

            key = self.keyboard.getKey()


#fsm decision making loop. read time for threshold duration and animated gesture duration. clap logic. validate state for fault (fail-safe), if yes, do nothing. user presence logic. quiet mode
#IDLE= start montoring if user is present
#MONITORING= gentle reminder if time threshold is met
#GENTLE_REMINDER= first gesture
#clap logic= snooze, acknowledge, escalate if no response
#ESCALATED_REMINDER= stronger animated wave
#clap logic= if no response, go back to monitoring
#ACKNOWLEDGED= head nod to user and return to monitoring
#QUIET_MODE= if time threshold is met, return to monitoring

    def update(self):
        """Evaluate the current FSM state, apply outputs, and perform any transitions."""
        now = self.robot.getTime()
        elapsed = now - self.state_start_time
        gesture_elapsed = now - self.gesture_phase_start

        claps = self.pending_claps
        self.pending_claps = 0

        if self.current_state not in Config.VALID_STATES:
            Config.log(f"[FAIL_SAFE] Invalid state detected: {self.current_state}")
            self.enter_state(Config.FAIL_SAFE)
            return

        if self.current_state == Config.FAIL_SAFE:
            return

        if not self.presence.user_present and self.current_state in Config.INTERACTION_STATES:
            Config.log("[FSM] User absent — returning to IDLE")
            self.enter_state(Config.IDLE)
            return

        if claps == 3:
            self.enter_state(Config.QUIET_MODE)
            return

        if self.current_state == Config.IDLE:
            if self.presence.user_present:
                self.enter_state(Config.MONITORING)

        elif self.current_state == Config.MONITORING:
            if elapsed >= self.gentle_threshold:
                self.enter_state(Config.GENTLE_REMINDER)

        elif self.current_state == Config.GENTLE_REMINDER:
            self.halt_robot.gentle_wave(gesture_elapsed)

            if claps == 1:
                self.update_adaptive_logic("quick")
                self.enter_state(Config.MONITORING)
            elif claps == 2:
                self.update_adaptive_logic("quick")
                self.enter_state(Config.ACKNOWLEDGED)
            elif elapsed >= self.escalation_threshold:
                self.update_adaptive_logic("escalated")
                self.enter_state(Config.ESCALATED_REMINDER)

        elif self.current_state == Config.ESCALATED_REMINDER:
            self.halt_robot.escalated_wave(gesture_elapsed)

            if claps == 1:
                self.enter_state(Config.GENTLE_REMINDER)
            elif claps == 2:
                self.enter_state(Config.ACKNOWLEDGED)
            elif elapsed >= Config.ESCALATED_TIMEOUT:
                Config.log("[FSM] Escalated reminder timed out — returning to MONITORING")
                self.enter_state(Config.MONITORING)

        elif self.current_state == Config.ACKNOWLEDGED:
            self.halt_robot.acknowledged_gesture(gesture_elapsed)

            if elapsed >= Config.ACKNOWLEDGED_GESTURE_DURATION:
                Config.log(
                    f"[FSM] Work cycle reset. Thresholds — gentle: {self.gentle_threshold:.1f}s, "
                    f"escalation: {self.escalation_threshold:.1f}s"
                )
                next_state = Config.MONITORING if self.presence.user_present else Config.IDLE
                self.enter_state(next_state)

        elif self.current_state == Config.QUIET_MODE:
            if elapsed >= self.quiet_duration:
                next_state = Config.MONITORING if self.presence.user_present else Config.IDLE
                Config.log(f"[FSM] Quiet mode expired — returning to {next_state}")
                self.enter_state(next_state)