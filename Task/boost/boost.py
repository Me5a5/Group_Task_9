import time

class BoostState:
    def __init__(self):
        self.nitro_count = 0
        self.is_boost_active = False
        self.boost_start_time = None
        self.peace_sign_seen_last_frame = False

def add_nitro(state, amount=1):
    state.nitro_count += amount
    print(f"[boost] Nitro collected! Total nitro: {state.nitro_count}")

def try_activate_boost(state, peace_sign_detected_this_frame):
    # figure out if this is a "new" gesture (rising edge)
    is_new_gesture = (
        peace_sign_detected_this_frame and not state.peace_sign_seen_last_frame
    )

    if is_new_gesture:
        if state.nitro_count > 0:
            state.nitro_count -= 1
            state.is_boost_active = True
            state.boost_start_time = time.time()
            print("[boost] KACHOW! Boost activated! Nitro left:", state.nitro_count)
        else:
            print("[boost] Peace sign detected but no nitro available. No boost.")

    # remember this frame's detection for next time
    state.peace_sign_seen_last_frame = peace_sign_detected_this_frame

def update_boost(state, boost_duration_seconds=1.5):
    if state.is_boost_active:
        time_elapsed = time.time() - state.boost_start_time
        if time_elapsed >= boost_duration_seconds:
            state.is_boost_active = False
            state.boost_start_time = None
            print("[boost] Boost window ended. Back to normal.")

def is_mcqueen_invulnerable(state):
    return state.is_boost_active

if __name__ == "__main__":
    # This just checks that we can create the object and print it.
    state = BoostState()
    print("Starting nitro count:", state.nitro_count)
    print("Is boost active?", state.is_boost_active)
