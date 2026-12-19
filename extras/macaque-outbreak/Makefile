CXX ?= g++
CXXFLAGS ?= -O2 -std=c++17 -Wall -Wextra
SDL_FLAGS := $(shell pkg-config --cflags --libs sdl2 2>/dev/null || printf '%s' '-l:libSDL2-2.0.so.0')
BIN := build/macaque-outbreak
.PHONY: all test clean
all: $(BIN)
$(BIN): src/main.cpp src/game.hpp src/render.hpp src/sdl_compat.hpp src/sound.hpp
	mkdir -p build
	$(CXX) $(CXXFLAGS) src/main.cpp -o $(BIN) $(SDL_FLAGS)
test: all
	$(BIN) --self-test
	SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy $(BIN) --smoke-test --preview tests/outbreak
clean:
	rm -rf build dist tests/*.ppm
