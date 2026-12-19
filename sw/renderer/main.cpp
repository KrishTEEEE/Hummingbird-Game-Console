#include <cmath>
#include "tgaimage.h"
#include "model.h"

constexpr int width = 4096;
constexpr int height = 4096;

constexpr TGAColor white = {255, 255, 255, 255}; // attention, BGRA order
constexpr TGAColor green = {0, 255, 0, 255};
constexpr TGAColor red = {0, 0, 255, 255};
constexpr TGAColor blue = {255, 128, 64, 255};
constexpr TGAColor yellow = {0, 200, 255, 255};

// draws a line connecting 2 vertices
// Consider the following parametrisation:
// x(t) = ax + (bx-ax)t
// y(t) = ay + (by-ay)t
// where 0 <= t <= 1
// To avoid line gaps, we need the intervals between each t val
// to cover every pixel along the longest orthogonal distance (along x or if m > 1, along y)
// ==> set t to have approx. as many divisions as there are pixels in this direction
// if m > 1, sweep x and y coord, which is the transpose
// if ax > bx, then we swap the 2 points to connect so it's always left to right

void line(int ax, int ay, int bx, int by, TGAImage &framebuffer, TGAColor color)
{
    bool steep = std::abs(by - ay) > std::abs(bx - ax);
    if (steep) // this also handles the vertical line edge case
    {
        std::swap(ax, ay);
        std::swap(bx, by);
    }
    if (ax > bx)
    {
        std::swap(ax, bx);
        std::swap(ay, by);
    }
    float y = ay;
    for (int x = ax; x <= bx; x++)
    {
        if (steep)
            framebuffer.set(std::round(y), x, color);
        else
            framebuffer.set(x, std::round(y), color);
        y += (by - ay) / static_cast<float>(bx - ax);
    }
}

void face(const int width, const int height, vec4 vert0, vec4 vert1, vec4 vert2, TGAImage &framebuffer, TGAColor color)
{
    // the vertices lie in a 3D space between -1 ... +1
    // we need to map it to the screen space
    float scale;
    if (width <= height)
        scale = 2 / static_cast<float>(width - 1); // width-1 because of midtread quantisation
    // we want to have a value zero
    else
        scale = 2 / static_cast<float>(height - 1);

    // quantization mapping: offset 1 so -1...1 is now 0...2, then divide by scale (or bin width) and round
    int ax_0, ay_0, ax_1, ay_1, ax_2, ay_2;
    ax_0 = std::round((vert0.x + 1) / scale);
    ay_0 = std::round((vert0.y + 1) / scale);
    ax_1 = std::round((vert1.x + 1) / scale);
    ay_1 = std::round((vert1.y + 1) / scale);
    ax_2 = std::round((vert2.x + 1) / scale);
    ay_2 = std::round((vert2.y + 1) / scale);

    line(ax_0, ay_0, ax_1, ay_1, framebuffer, color);
    line(ax_1, ay_1, ax_2, ay_2, framebuffer, color);
    line(ax_0, ay_0, ax_2, ay_2, framebuffer, color);
}

std::tuple<int, int> project(vec4 v)
{
    return {std::round((v.x + 1.) * (width - 1) / 2), std::round((v.y + 1.) * (height - 1) / 2)};
}

int main(int argc, char **argv)
{
    TGAImage framebuffer(width, height, TGAImage::RGB);

    Model model("obj/diablo3_pose/diablo3_pose.obj");

    for (int i = 0; i < model.nfaces(); i++)
    {
        auto [ax, ay] = project(model.vert(i, 0));
        auto [bx, by] = project(model.vert(i, 1));
        auto [cx, cy] = project(model.vert(i, 2));
        line(ax, ay, bx, by, framebuffer, red);
        line(bx, by, cx, cy, framebuffer, red);
        line(ax, ay, cx, cy, framebuffer, red);
    }

    for (int i = 0; i < model.nverts(); i++)
    {
        auto [ax, ay] = project(model.vert(i));
        framebuffer.set(ax, ay, white);
    }

    // for(int i = 0; i < model.nfaces(); i++){
    //     face(model.vert(i, 0), model.vert(i, 1), model.vert(i, 2), framebuffer, red);
    // }

    // int ax = 7, ay = 3;
    // int bx = 12, by = 37;
    // int cx = 62, cy = 53;

    // line(ax, ay, bx, by, framebuffer, blue);
    // line(cx, cy, bx, by, framebuffer, green);
    // line(cx, cy, ax, ay, framebuffer, yellow);
    // line(ax, ay, cx, cy, framebuffer, red);

    // framebuffer.set(ax, ay, white);
    // framebuffer.set(bx, by, white);
    // framebuffer.set(cx, cy, white);

    framebuffer.write_tga_file("framebuffer.tga");
    return 0;
}
