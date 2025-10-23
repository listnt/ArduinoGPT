#include <Wire.h>
#include <LiquidCrystal_I2C.h>

int digitalPin = 2;  
int analogPin = A0;   // KY-037 analog interface

int digitalVal;       // digital readings
int lastButtonState = 0;    // previous state of the button

int analogVal;        // analog readings

int currentRow = 0;


LiquidCrystal_I2C lcd(0x27,16,2);  // Устанавливаем дисплей

void clearLine(int row) {
  lcd.setCursor(0, row);
  lcd.print("                "); // 16 spaces
}

void setup()
{
  lcd.init();                     
  lcd.backlight();// Включаем подсветку дисплея

  pinMode(digitalPin,INPUT); 
  pinMode(analogPin, INPUT);
  pinMode(4, INPUT);

  // Print a message to the LCD
  lcd.print("Hello, world!");
  lcd.setCursor(0, 1); // Set cursor to the second line, first column
  lcd.print("Arduino I2C LCD");

  Serial.begin(250000);
}

void loop()
{

  digitalVal = digitalRead(digitalPin);

  if (digitalVal != lastButtonState){
    if (digitalVal==HIGH){
      Serial.write(1);
      lcd.clear();
      lcd.print("Recording...");
    }else{
      Serial.write(0);
      lcd.clear();
      lcd.print("Stopped");
    }
  }

  if (digitalVal==HIGH){
    analogVal = analogRead(analogPin) >> 2;  // 10-bit -> 8-bit
    Serial.write(analogVal);  
  }



  lastButtonState = digitalVal;

  if (Serial.available()) {
    String line = Serial.readStringUntil('\n');
    line.trim();

    // If more than 2 lines, start from top again (clear only top)
    if (currentRow >= 2) {
      currentRow = 0;
    }

    clearLine(currentRow);
    lcd.setCursor(0, currentRow);
    lcd.print(line.substring(0, 16));

    currentRow++;
  }
}



