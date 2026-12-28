#include <Servo.h>
Servo servo0;
Servo servo1;
Servo servo2;
Servo servo3;
Servo servo4;
Servo servo5;
#define CB0 12
#define CB1 11
#define CB2 10
#define BT  2
#define BAT   1
#define TAT   0
String dataa = "";
char mang[20];
char *token1, *token2, *token3, *token4;
int loai = 0, modee = 0;
int modee_s = 0, runn_s = 0, st_s = 0;
int luc = 0, lam = 0, doo = 0, st = 0, g1 = 0, g2 = 0, g3 = 0, runn = 0, bt = 0;
unsigned long int time_gui = 0;
int goc1 = 0, goc2 = 0, goc3 = 0, goc4 = 0, goc5 = 0;
int goc11 = 0, goc22 = 0, goc33 = 0, goc44 = 0, goc55 = 0;
unsigned long int time_sv1 = 0, time_sv2 = 0, time_sv3 = 0, time_sv4 = 0, time_sv5 = 0;
unsigned long int time_chuyen = 0, time_a = 0, time_goc = 2000, time_cho = 0;
int lan = 0, lan_td = 0;
int dlay = 20, a = 0, donee = 0, dk_day = 0, dk_days = 0;
//*****************************************************************************************//
void setup() {
  Serial.begin(9600);
  // put your setup code here, to run once:
  pinMode(CB0, INPUT_PULLUP);
  pinMode(CB1, INPUT_PULLUP);
  pinMode(CB2, INPUT_PULLUP);
  pinMode(BT, OUTPUT);
  digitalWrite(BT, TAT);
  servo0.attach(9);
  servo1.attach(8);
  servo2.attach(7);
  servo3.attach(6);
  servo4.attach(5);
  servo5.attach(4);
  servo0.write(0);
  servo1.write(5);
  servo2.write(80);
  servo3.write(100);
  servo4.write(75);
  servo5.write(115);
  goc11 = 5;
  goc22 = 80;
  goc33 = 100;
  goc44 = 75;
  goc55 = 115;
  goc1 = 5;
  goc2 = 80;
  goc3 = 100;
  goc4 = 75;
  goc5 = 115;
  delay(1000);
  gui_du_lieu();
}
//*****************************************************************************************//
void loop() {
//  digitalWrite(BT,BAT);
//  dayy();
//  delay(2500);
//  thu();
//  delay(2500);
  stopp();
  gui_du_lieu_2();
  if (modee == 0) {
    Auto();
  }
  else {
    Manual();
  }
}
//*****************************************************************************************//
void serialEvent() {
  while (Serial.available()) {
    dataa = Serial.readStringUntil('\n');
    dataa.toCharArray(mang, 20);
    token1 = strtok(mang, "|");
    token2 = strtok(NULL, "|");
    String st1(token1);
    String st2(token2);
    if (st1 == "a") {
      modee = st2.toInt();
      st = 0;
    }
    if (st1 == "b") st = st2.toInt();
    if(modee == 1){
      if (st1 == "c") g1 = st2.toInt();
      if (st1 == "d") g2 = st2.toInt();
      if (st1 == "e") g3 = st2.toInt();
      if (st1 == "f") bt = st2.toInt();
      if (st1 == "h") dk_day = st2.toInt();
    }
    if (st1 == "g") {
      donee = 1;
      loai = st2.toInt();
    }
    
  }
}
//*****************************************************************************************//
void Auto() {
  if (st == 1) {
    if (digitalRead(CB0) == 0) {
      digitalWrite(BT, BAT);
      if (lan == 0) {
        delay(200);
        dayy();
        delay(1000);
        thu();
        time_cho = millis();
        lan = 1;
      }
    }
    if (digitalRead(CB1) == 0) {
      //delay(0);
      digitalWrite(BT, TAT);
      delay(500);
      runn = 1;
      donee = 0;
      time_gui = 0;
      gui_du_lieu();
      while (donee == 0) {
        serialEvent();
        stopp();
        if (st == 2) break;
      }
      delay(100);
      runn = 0;
      gui_du_lieu();
      digitalWrite(BT, BAT);
      while (digitalRead(CB1) == 0) {
        digitalWrite(BT, BAT);
        serialEvent();
        stopp();
        delay(100);
      }
      delay(100);
    }
    if (loai == 1) {
      if (digitalRead(CB2) == 0) {
        delay(100);
        digitalWrite(BT, TAT);
        gap_1();
        doo++;
        gui_du_lieu();
        lan = 0;
      }
    }
    else if (loai == 2) {
      if (digitalRead(CB2) == 0) {
        delay(100);
        digitalWrite(BT, TAT);
        gap_2();
        luc++;
        gui_du_lieu();
        lan = 0;
      }
    }
    else {
      if (digitalRead(CB2) == 0) {
        delay(100);
        digitalWrite(BT, TAT);
        gap_3();
        lam++;
        gui_du_lieu();
        lan = 0;
      }
    }
    if (millis() - time_cho >= 60000) {
      lan = 0;
    }
  }
}

//*****************************************************************************************//
void Manual() {
  if (st == 1) {
    if (g1 == 1) {
      gap_1();
      g1 = 0;
    }
    if (g2 == 1) {
      gap_2();
      g2 = 0;
    }
    if (g3 == 1) {
      gap_3();
      g3 = 0;
    }
    if (bt == 0) {
      digitalWrite(BT, TAT);
    }
    else {
      digitalWrite(BT, BAT);
    }
    if(dk_days != dk_day){
      if (dk_day == 1){
        dayy();
      }
      else{
        thu();
      }
      dk_days = dk_day;
    }
  }
}
//*****************************************************************************************//
void gui_du_lieu_2() {
  if (modee != modee_s || st != st_s || runn != runn_s) {
    gui_du_lieu();
    modee_s = modee;
    st_s = st;
    runn_s = runn;
  }
}
//*****************************************************************************************//
void gui_du_lieu() {
  if (millis() - time_gui >= 200) {
    Serial.print(modee);
    Serial.print("|");
    Serial.print(st);
    Serial.print("|");
    Serial.print(runn);
    Serial.print("|");
    Serial.print(luc);
    Serial.print("|");
    Serial.print(doo);
    Serial.print("|");
    Serial.println(lam);
    time_gui = millis();
  }
}
//*****************************************************************************************//
void stopp() {
  while (st == 2) {
    serialEvent();
    digitalWrite(BT, TAT);
    gui_du_lieu();
  }
}
//***********************************************************************************************************
void servoo1(int goc) {
  if (millis() - time_sv1 >= dlay) {
    if (goc11 < goc) {
      goc11++;
      time_sv1 = millis();
    }
    else if (goc11 > goc) {
      goc11--;
      time_sv1 = millis();
    }
  }
  servo1.write(goc11);
}
//***********************************************************************************************************
void servoo2(int goc) {
  if (millis() - time_sv2 >= dlay) {
    if (goc22 < goc) {
      goc22++;
      time_sv2 = millis();
    }
    else if (goc22 > goc) {
      goc22--;
      time_sv2 = millis();
    }
  }
  servo2.write(goc22);
}
//***********************************************************************************************************
void servoo3(int goc) {
  if (millis() - time_sv3 >= dlay) {
    if (goc33 < goc) {
      goc33++;
      time_sv3 = millis();
    }
    else if (goc33 > goc) {
      goc33--;
      time_sv3 = millis();
    }
  }
  servo3.write(goc33);
}
//***********************************************************************************************************
void servoo4(int goc) {
  if (millis() - time_sv4 >= dlay) {
    if (goc44 < goc) {
      goc44++;
      time_sv4 = millis();
    }
    else if (goc44 > goc) {
      goc44--;
      time_sv4 = millis();
    }
  }
  servo4.write(goc44);
}
//***********************************************************************************************************
void servoo5(int goc) {
  if (millis() - time_sv5 >= dlay) {
    if (goc55 < goc) {
      goc55++;
      time_sv5 = millis();
    }
    else if (goc55 > goc) {
      goc55--;
      time_sv5 = millis();
    }
  }
  servo5.write(goc55);
}
//***********************************************************************************************************
void vitri(int g1, int g2, int g3, int g4, int g5) {
  goc1 = g1;
  goc2 = g2;
  goc3 = g3;
  goc4 = g4;
  goc5 = g5;
}
//***********************************************************************************************************
void test_goc() {
  servoo1(goc1);
  servoo2(goc2);
  servoo3(goc3);
  servoo4(goc4);
  servoo5(goc5);
}
//*******************
void gap_1() {
  a = 0;
  while (a < 10) {
    if (millis() - time_chuyen >= time_goc) {
      a++;
//      if (a >= 4)  a = 4;
      time_chuyen = millis();
    }
    gapp();
    if (a == 5) {
      time_goc = 1700;
      dlay = 20;
      vitri(65, 80, 100, 170, 70);
    }
    if (a == 6) {
      time_goc = 1500;
      dlay = 20;
      vitri(65, 35, 150, 170, 70);
    }
    if (a == 7) {
      dlay = 5;
      time_goc = 800;
      vitri(65, 35, 150, 170, 115);
    }
    if (a == 8) {
      dlay = 20;
      time_goc = 1500;
      vitri(65, 80, 100, 170, 115);
    }
    if (a == 9) {
      time_goc = 1800;
      dlay = 20;
      vitri(5, 80, 100, 75, 115);
    }
    servoo1(goc1);
    servoo2(goc2);
    servoo3(goc3);
    servoo4(goc4);
    servoo5(goc5);
  }
}
//***********************************************************************************************************
void gap_2() {
  a = 0;
  while (a < 10) {
    if (millis() - time_chuyen >= time_goc) {
      a++;
      //      if (a >= 4)  a = 4;
      time_chuyen = millis();
    }
    gapp();
    if (a == 5) {
      time_goc = 1700;
      dlay = 20;
      vitri(85, 80, 100, 170, 70);
    }
    if (a == 6) {
      time_goc = 1500;
      dlay = 20;
      vitri(85, 50, 150, 170, 70);
    }
    if (a == 7) {
      dlay = 5;
      time_goc = 800;
      vitri(85, 50, 150, 170, 115);
    }
    if (a == 8) {
      dlay = 20;
      time_goc = 1500;
      vitri(85, 80, 100, 170, 115);
    }
    if (a == 9) {
      time_goc = 1800;
      dlay = 20;
      vitri(5, 80, 100, 75, 115);
    }
    servoo1(goc1);
    servoo2(goc2);
    servoo3(goc3);
    servoo4(goc4);
    servoo5(goc5);
  }
}
//***********************************************************************************************************
void gap_3() {
  a = 0;
  while (a < 10) {
    if (millis() - time_chuyen >= time_goc) {
      a++;
//      if (a >= 4)  a = 4;
      time_chuyen = millis();
    }
    gapp();
    if (a == 5) {
      time_goc = 1700;
      dlay = 20;
      vitri(105, 80, 100, 170, 70);
    }
    if (a == 6) {
      time_goc = 1500;
      dlay = 20;
      vitri(105, 50, 150, 170, 70);
    }
    if (a == 7) {
      dlay = 5;
      time_goc = 800;
      vitri(105, 50, 150, 170, 115);
    }
    if (a == 8) {
      dlay = 20;
      time_goc = 1500;
      vitri(105, 80, 100, 170, 115);
    }
    if (a == 9) {
      time_goc = 1800;
      dlay = 20;
      vitri(5, 80, 100, 75, 115);
    }
    servoo1(goc1);
    servoo2(goc2);
    servoo3(goc3);
    servoo4(goc4);
    servoo5(goc5);
  }
}
//------------------------------------------------
void gapp() {
  if (a == 1) {
    time_goc = 2000;
    dlay = 15;
    vitri(5, 55, 110, 170, 115);
  }
  if (a == 2) {
    time_goc = 1200;
    vitri(5, 55, 140, 170, 115);
  }
  if (a == 3) {
    time_goc = 800;
    dlay = 5;
    vitri(5, 55, 140, 170, 70);
  }
  if (a == 4) {
    dlay = 20;
    vitri(5, 80, 100, 170, 70);
  }
}
//****************************************************************************************
void dayy() {
  if (lan_td == 0) {
    for ( int k = 0; k < 150; k++) {
      servo0.write(k);
      k++;
      delay(5);
    }
    lan_td = 1;
  }
}
//****************************************************************************************
void thu() {
  if (lan_td == 1) {
    for ( int k = 150; k > 0; k--) {
      servo0.write(k);
      k--;
      delay(1);
    }
    lan_td = 0;
  }

}
//*****************************************************************************************//
