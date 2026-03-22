import pygame
from OpenGL.GL import *
from OpenGL.GL.shaders import compileProgram, compileShader
import pyrr
import numpy as np

from graphics import *
from player import *

pygame.init()

WIDTH = 1000
HEIGHT = 750
ASPECT_RATIO = WIDTH/HEIGHT
FOVY = 45  
NEAR = 0.1
FAR = 80


class Game:
	def __init__(self):
		
		self.create_window()

		self.setup_opengl()

		self.shaderProgram = self.createShader("shaders/main.vert", "shaders/main.frag")

		self.setup_projection()

		
		self.object = Object("assets/models/rect.obj")
		self.object.position[2] = -6.0
		self.player = Player()

		self.state = "ingame"

	def create_window(self):
		self.displayFlags = pygame.DOUBLEBUF | pygame.OPENGL
		self.win = pygame.display.set_mode((WIDTH, HEIGHT), self.displayFlags)
		pygame.display.set_caption("Racing The Dark (pyweek 41)")

	def setup_opengl(self):
		glClearColor(0.2, 0.0, 0.0, 0.0)
		glDisable(GL_CULL_FACE)
		glEnable(GL_DEPTH_TEST)
		pygame.display.gl_set_attribute(pygame.GL_CONTEXT_MAJOR_VERSION, 3)
		pygame.display.gl_set_attribute(pygame.GL_CONTEXT_MINOR_VERSION, 3)
		pygame.display.gl_set_attribute(pygame.GL_CONTEXT_PROFILE_MASK, pygame.GL_CONTEXT_PROFILE_CORE)

	def createShader(self, vertex_filepath, fragment_filepath):
		with open(vertex_filepath,'r') as f:
			vertex_src = f.readlines()

		with open(fragment_filepath,'r') as f:
			fragment_src = f.readlines()

		shader = compileProgram(compileShader(vertex_src, GL_VERTEX_SHADER),
								compileShader(fragment_src, GL_FRAGMENT_SHADER))
		return shader


	def setup_projection(self):
		glUseProgram(self.shaderProgram)
		projection_transform = pyrr.matrix44.create_perspective_projection(
			fovy = FOVY, aspect = 640/480,
			near = NEAR, far = FAR, dtype=np.float32
		)
		glUniformMatrix4fv(
			glGetUniformLocation(self.shaderProgram, "u_projection"),
			1, GL_FALSE, projection_transform
		)

	def mainLoop(self):
		run = True
		moveForward = False
		moveBackward = False
		turnRight = False
		turnLeft = False
		while run:
			for event in pygame.event.get():
				if event.type == pygame.QUIT:
					run = False
				if event.type == pygame.KEYDOWN:
					if event.key == pygame.K_w:
						moveForward = True
					if event.key == pygame.K_s:
						moveBackward = True
					if event.key == pygame.K_e:
						turnRight = True
					if event.key == pygame.K_q:
						turnLeft = True
				if event.type == pygame.KEYUP:
					if event.key == pygame.K_w:
						moveForward = False
					if event.key == pygame.K_s:
						moveBackward = False
					if event.key == pygame.K_e:
						turnRight = False
					if event.key == pygame.K_q:
						turnLeft = False

			if moveForward:
				self.player.acceleration = 0.00003
				if moveBackward:
					self.player.acceleration = 0
			elif moveBackward:
				self.player.acceleration = -0.00001
				
			else:
				self.player.acceleration = 0
			glUseProgram(self.shaderProgram)
			self.player.update()
			if turnLeft:
				self.player.direction[1] += 0.1
			if turnRight:
				self.player.direction[1] -= 0.1
			glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)

			self.player.draw(self.shaderProgram)
			self.object.draw(self.shaderProgram)
			pygame.display.flip()
	def end(self):
		pass



game = Game()
game.mainLoop()
game.end()