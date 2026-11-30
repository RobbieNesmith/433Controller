const int RADIO_PIN = 12;

const int REPEAT_COUNT = 5;
const int REPEAT_DELAY = 5000;

const int STATE_AWAIT = 0;
const int STATE_PULSELENGTH = 1;
const int STATE_SHORTLENGTH = 2;
const int STATE_LONGLENGTH = 3;
const int STATE_COMMANDLENGTH = 4;
const int STATE_COMMAND = 5;
const int STATE_SENDINGCOMMAND = 6;

int pulseLength;
int shortLength;
int longLength;
int commandLength;
bool command[32];
int receivedBitIndex = 0;
bool dirtyCommand = false;
int state = STATE_AWAIT;

void resetCommand() {
    receivedBitIndex = 0;
    dirtyCommand = false;
}

void setup() {
  pinMode(RADIO_PIN, OUTPUT);
  digitalWrite(RADIO_PIN, 0);
  // put your setup code here, to run once:
  Serial.begin(9600);
}

void loop() {
  // put your main code here, to run repeatedly:
  if (state == STATE_SENDINGCOMMAND) {
    // send to radio on pin 12 if not dirty
    if (!dirtyCommand) {
      // Serial.println("Sending command!");

      for (int repeat = 0; repeat < REPEAT_COUNT; repeat ++) {
        for (int commandIndex = 0; commandIndex < commandLength; commandIndex ++) {
          digitalWrite(RADIO_PIN, HIGH);
          if (command[commandIndex]) {
            delayMicroseconds(longLength);
            digitalWrite(RADIO_PIN, LOW);
            delayMicroseconds(pulseLength - longLength);
          } else {
            delayMicroseconds(shortLength);
            digitalWrite(RADIO_PIN, LOW);
            delayMicroseconds(pulseLength - shortLength);
          }
        }
        delayMicroseconds(REPEAT_DELAY);
      }
    } else {
      // Serial.println("Not sending dirty command!");
    }
    resetCommand();
    state = STATE_AWAIT;
  }
}

void serialEvent() {
  while (Serial.available()) {
    // get the new byte:
    char inChar = (char)Serial.read();

    if (inChar == 'P') {
      // Serial.println("Resetting");
      resetCommand();
      state = STATE_PULSELENGTH;
    }

    switch(state) {
      case STATE_PULSELENGTH:
        //Serial.print("Handling pulse length: ");
        pulseLength = Serial.parseInt(SKIP_NONE);
        if (pulseLength == 0) {
          dirtyCommand = true;
        }
        // Serial.println(pulseLength);
        state = STATE_SHORTLENGTH;
        break;
      case STATE_SHORTLENGTH:
        //Serial.print("Handling short length: ");
        shortLength = Serial.parseInt(SKIP_NONE);
        if (shortLength == 0) {
          dirtyCommand = true;
        }
        // Serial.println(shortLength);
        state = STATE_LONGLENGTH;
        break;
      case STATE_LONGLENGTH:
        //Serial.print("Handling long length: ");
        longLength = Serial.parseInt(SKIP_NONE);
        if (longLength == 0) {
          dirtyCommand = true;
        }
        // Serial.println(longLength);
        state = STATE_COMMANDLENGTH;
        break;
      case STATE_COMMANDLENGTH:
        //Serial.print("Handling command length: ");
        commandLength = Serial.parseInt(SKIP_NONE);
        if (commandLength == 0) {
          dirtyCommand = true;
        }
        // Serial.println(commandLength);
        state = STATE_COMMAND;
        break;
      case STATE_COMMAND:
        //Serial.print("Handling command character ");
        // Serial.println(receivedBitIndex);
        if (inChar == 'S' || inChar == 's') {
          command[receivedBitIndex] = false;
          receivedBitIndex ++;
        } else if (inChar == 'L' || inChar == 'l') {
          command[receivedBitIndex] = true;
          receivedBitIndex ++;
        } else {
          dirtyCommand = true;
        }
        if (receivedBitIndex >= commandLength) {
          state = STATE_SENDINGCOMMAND;
        }
      break;
    }
  }
}