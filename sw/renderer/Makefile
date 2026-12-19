CXX      ?= c++
CXXFLAGS ?= -std=c++17 -O2 -Wall -Wno-missing-braces

renderer: main.cpp tgaimage.cpp model.cpp tgaimage.h geometry.h model.h
	$(CXX) $(CXXFLAGS) -o $@ main.cpp tgaimage.cpp model.cpp

run: renderer
	./renderer

clean:
	rm -f renderer framebuffer.tga
