<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/cnr437/cnr437/main/assets/servo-narrow-dark.svg">
  <source media="(max-width: 600px)" srcset="https://raw.githubusercontent.com/cnr437/cnr437/main/assets/servo-narrow-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/cnr437/cnr437/main/assets/servo-dark.svg">
  <img src="https://raw.githubusercontent.com/cnr437/cnr437/main/assets/servo-light.svg" width="100%" alt="Animation: a brushless motor moves an arm to its setpoint through a timing belt, with live plots of the arm angle and the three phase currents">
</picture>

<sub>The motion above is a real run of my PID controller, <a href="https://github.com/ivmech/ivPID">ivPID</a>, on a simulated servo. <a href="https://github.com/cnr437/cnr437/blob/main/tools/make_banner.py">See how it is made.</a></sub>

# Hi, I'm Caner

Mechatronics engineer on Earth. I like making things move. I co-founded [Ivmech Mechatronics](https://www.ivmech.com/), and most of my work lives at [@ivmech](https://github.com/ivmech).

### Control
- **[ivPID](https://github.com/ivmech/ivPID)**: a PID controller for Python in one file, with no dependencies
- **[Analog PID light tracker](https://github.com/cnr437/analog-pid-light-tracker)** (2010): a 2-axis turret that follows light, with the PID built from op-amps
- **[Face-tracking servo](https://github.com/cnr437/face-tracking-servo)** (2010): a camera that keeps a face centered, with OpenCV and a Kalman filter

### Vision on Raspberry Pi
<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/cnr437/cnr437/main/assets/ivport-narrow-dark.svg">
  <source media="(max-width: 600px)" srcset="https://raw.githubusercontent.com/cnr437/cnr437/main/assets/ivport-narrow-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/cnr437/cnr437/main/assets/ivport-dark.svg">
  <img src="https://raw.githubusercontent.com/cnr437/cnr437/main/assets/ivport-light.svg" width="100%" alt="Animation: an IVPort board routes its own traces, then switches four cameras onto one Raspberry Pi camera port while a Samur board clicks its relays">
</picture>

- **[IVPort](https://github.com/ivmech/ivport)** and **[IVPort V2](https://github.com/ivmech/ivport-v2)**: multiplexers that put up to 16 camera modules on one CSI port
- **[IVPort Stereo CM](https://github.com/ivmech/ivport-stereo-cm)**: a Compute Module carrier with two synchronized cameras
- **[PitFusion](https://github.com/ivmech/pitfusion)**: thermal and visible cameras in one module

### Boards and measurement
- **[Samur](https://github.com/ivmech/samur_mainboard)**: a relay and I/O board for Raspberry Pi, with a [Python module](https://github.com/ivmech/samur) and an [MQTT daemon](https://github.com/ivmech/SamurMQTT)
- **[IViny](https://github.com/ivmech/iviny)**: a small USB data acquisition device built on an ATtiny85, with a [PC scope](https://github.com/ivmech/iviny-scope)
- **[x-IMU-Python](https://github.com/ivmech/x-IMU-Python)**: Python modules for reading the x-IMU inertial sensor

### Robots
- **[Robin M1 for Android](https://github.com/ivmech/robin-m1-android)**: the Robstep Robin M1 app, brought back to current Android versions

Also: BLDC motor test software, CAD automation for CATIA and Inventor, and a few Android apps for our own hardware.
