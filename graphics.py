from OpenGL.GL import *
from OpenGL.GL.shaders import compileProgram, compileShader
import pygame

import pyrr

import numpy as np

class Mesh:
	def __init__(self, path):
		vertices = load_obj(path)

		self.numVertices = len(vertices) // 8

		self.vbo = glGenBuffers(1)
		self.vao = glGenVertexArrays(1)
		glBindBuffer(GL_ARRAY_BUFFER, self.vbo)
		glBufferData(GL_ARRAY_BUFFER, vertices.nbytes, vertices, GL_STATIC_DRAW)
		glBindVertexArray(self.vao)
		stride = 32  # 8 floats * 4 bytes

		glEnableVertexAttribArray(0)
		glEnableVertexAttribArray(1)
		glEnableVertexAttribArray(2)
		glVertexAttribPointer(0, 3, GL_FLOAT, GL_FALSE, stride, ctypes.c_void_p(0))   # pos
		glVertexAttribPointer(1, 2, GL_FLOAT, GL_FALSE, stride, ctypes.c_void_p(12))  # uv
		glVertexAttribPointer(2, 3, GL_FLOAT, GL_FALSE, stride, ctypes.c_void_p(20))  # normal

	def use(self):
		glBindBuffer(GL_ARRAY_BUFFER, self.vbo)


def load_obj(filepath):
    positions = []
    uvs = []
    normals = []
    vertices = []

    with open(filepath, 'r') as f:
        for line in f:
            parts = line.strip().split()
            if not parts:
                continue

            if parts[0] == 'v':
                positions.append((float(parts[1]), float(parts[2]), float(parts[3])))
            elif parts[0] == 'vt':
                uvs.append((float(parts[1]), float(parts[2])))
            elif parts[0] == 'vn':
                normals.append((float(parts[1]), float(parts[2]), float(parts[3])))
            elif parts[0] == 'f':
                face = []
                for vert in parts[1:]:
                    indices = vert.split('/')
                    pos_idx = int(indices[0]) - 1
                    uv_idx  = int(indices[1]) - 1 if len(indices) > 1 and indices[1] else 0
                    nrm_idx = int(indices[2]) - 1 if len(indices) > 2 and indices[2] else 0
                    face.append((pos_idx, uv_idx, nrm_idx))

                # triangulate (fan triangulation, works for convex faces)
                for i in range(1, len(face) - 1):
                    for corner in (face[0], face[i], face[i + 1]):
                        p = positions[corner[0]]
                        u = uvs[corner[1]]      if uvs     else (0.0, 0.0)
                        n = normals[corner[2]]  if normals else (0.0, 1.0, 0.0)
                        vertices.extend([p[0], p[1], p[2], u[0], u[1], n[0], n[1], n[2]])

    return np.array(vertices, dtype=np.float32)

class Object:
	def __init__(self, path):
		self.mesh = Mesh(path)
		self.position = [0.0, 0.0, -3.0]
		self.rotation = [0.0, 0.0, 0.0]
		self.scale = [1.0, 1.0, 1.0]
	def getModelMatrix(self):
		model_transform = pyrr.matrix44.create_identity(dtype=np.float32)
		model_transform = pyrr.matrix44.multiply(
			m1=model_transform,
			m2=pyrr.matrix44.create_from_eulers(
				eulers = np.radians(self.rotation),
				dtype=np.float32
			)
		)
		model_transform = pyrr.matrix44.multiply(
			m1=model_transform,
			m2=pyrr.matrix44.create_from_translation(
				vec = self.position,
				dtype=np.float32
			)
		)

		return model_transform



	def draw(self, shaderProgram):
		self.mesh.use()
		model = self.getModelMatrix()
		modelLocation = glGetUniformLocation(shaderProgram, "u_model")
		glUniformMatrix4fv(modelLocation, 1, GL_FALSE, model)
		glDrawArrays(GL_TRIANGLES, 0, self.mesh.numVertices)


class Camera:
	def __init__(self):
		self.position = [0.0, 0.0, 0.0]
		self.rotation = [0.0, 0.0]
		self.forward = [0.0, 0.0, 0.0]
	def update(self, shaderProgram):
		target = np.array(
			[
			self.position[0] + self.forward[0],
			self.position[1] + self.forward[1],
			self.position[2] + self.forward[2]
			],
			dtype=np.float32)
		pos = np.array(self.position, dtype=np.float32)
		up = np.array([0.0, 1.0, 0.0], dtype=np.float32)
		lookmatrix = pyrr.matrix44.create_look_at(pos, target, up, dtype=np.float32)

		viewLocation = glGetUniformLocation(shaderProgram, "u_view")
		glUniformMatrix4fv(viewLocation, 1, GL_FALSE, lookmatrix)


class Material:
    def __init__(self, filepath):
        self.texture = glGenTextures(1)
        glBindTexture(GL_TEXTURE_2D, self.texture)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_REPEAT)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_REPEAT)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_NEAREST)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
        image = pygame.image.load(filepath).convert()
        image_width, image_height = image.get_rect().size
        image_data = pygame.image.tostring(image, "RGBA")
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, image_width, image_height, 0, GL_RGBA, GL_UNSIGNED_BYTE, image_data)
        glGenerateMipmap(GL_TEXTURE_2D)
    def use(self):
        glActiveTexture(GL_TEXTURE0)
        glBindTexture(GL_TEXTURE_2D, self.texture)
    def destroy(self):
        glDeleteTextures(1, (self.texture,))
