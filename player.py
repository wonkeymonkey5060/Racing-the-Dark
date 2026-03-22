from graphics import *
import numpy as np

class Player:
	def __init__(self):
		self.position = [0, 0, 0]
		self.direction = [-30, -90]   # cameras direction
		self.object = Object("assets/models/rect.obj")
		self.forward = [1.0, 0.0, 0.0]  # forward vector of the camera
		self.forward2d = [1.0, 0.0]   # forward vector of the camera, flat version
		self.carForward = [1.0, 0.0]    # forward vector of the car, flat
		self.tireForward = [1.0, 0.0]   # forward vector of the front tires, flat
		self.camera = Camera()

		self.material = Material("assets/textures/wood.png")

		self.carDirection = self.direction[1]
		self.tireDirection = self.direction[1]

		self.velocity = [0, 0]   # velocity of the car  -  x, z,   car never moves upward
		self.speed = 0  # variable to hold speed, does not move the car itself

		self.acceleration = 0   # change this value to accelerate the car in direction of the tires
	def updateVectors(self):
		rx = np.radians(self.direction[0])
		ry = np.radians(self.direction[1])
		sinx = np.sin(rx)
		siny = np.sin(ry)

		cosx = np.cos(rx)
		cosy = np.cos(ry)

		self.forward = [
		-cosy * cosx, 
		sinx,
		siny * cosx]

		self.forward2d = [cosy, siny]

		ry = np.radians(self.tireDirection)

		self.tireForward = [np.cos(ry), np.sin(ry)]

	def update(self):

		self.updateVectors()
		#self.position[0] += self.forward2d[1]*0.00011
		#self.position[2] += self.forward2d[0]*0.00011

		self.velocity[1] += self.forward2d[1]*self.acceleration
		self.velocity[0] += -self.forward2d[0]*self.acceleration
		self.velocity[1] *= (0.999/(self.speed/10000 + 1))
		self.velocity[0] *= (0.999/(self.speed/10000  + 1))

		self.position[0] += self.velocity[0]
		self.position[2] += self.velocity[1]

		self.object.position[0] = self.position[0]
		self.object.position[2] = self.position[2]
		self.object.position[1] = self.position[1]+0.3
		self.speed = self.velocity[0]**2+self.velocity[1]**2   # skip square root, not needed
		self.tireDirection += (self.direction[1]-self.tireDirection)/120
		self.carDirection += (self.tireDirection-self.carDirection)*((self.speed)*300)
		print(self.carDirection, self.tireDirection)
		self.camera.position = [
		self.object.position[0]-self.forward[0]*9.5,
		self.object.position[1]-self.forward[1]*9.5,
		self.object.position[2]-self.forward[2]*9.5,
		]
		self.camera.forward = self.forward
		self.object.rotation[2] = -self.carDirection + 90
	def draw(self, shaderProgram):
		self.camera.update(shaderProgram)
		self.material.use()
		self.object.draw(shaderProgram)
		