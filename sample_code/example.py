def add(a,b):
	# bad spacing intentionally
	return a+b


def factorial(n):
	result=1
	for i in range(1,n+1):
		if i%2==0:
			result*=i
		else:
			result*=i
	return result


class Example:
	def method(self,x,y,z):
		if x>0 and y>0 and z>0:
			return x+y+z
		elif x>0 and y>0 and z==0:
			return x+y
		elif x>0 and y==0 and z>0:
			return x+z
		elif x==0 and y>0 and z>0:
			return y+z
		else:
			return 0
