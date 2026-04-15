#include <Arduino.h>    
void setup(){
    Serial.begin(115200);

}
void loop(){
    Serial.print('hello');
    delay(1000);
}