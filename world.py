class MainRoad:
	def __init__(self, startx, starty, endx, endy):
		self.startx = startx
		self.starty = starty
		self.endx = endx
		self.endy = endy
	def createMesh(self):
		pass
class BranchRoad:
	def __init__(self, mainRoad1, angle, length):
		self.mainRoad1 = mainRoad1
		self.angle = angle
		self.length = length
class World:
	def __init__(self):
		mainRoads = [MainRoad(0, 0, 0, 30)]
		branchRoads = []
	def branch(self):
		branchRoads.append[BranchRoad(mainRoads(mainRoads.length-1))]