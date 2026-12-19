#include <cmath>
#include <tuple>
#include "tgaimage.h"
#include "model.h"

constexpr int width = 128;
constexpr int height = 128;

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

void triangle(int ax, int ay, int bx, int by, int cx, int cy, TGAImage &framebuffer, TGAColor color)
{
    line(ax, ay, bx, by, framebuffer, color);
    line(bx, by, cx, cy, framebuffer, color);
    line(cx, cy, ax, ay, framebuffer, color);
}

std::tuple<int, int> project(vec4 v)
{
    return {std::round((v.x + 1.) * (width - 1) / 2), std::round((v.y + 1.) * (height - 1) / 2)};
}

int main(int argc, char **argv)
{
    TGAImage framebuffer(width, height, TGAImage::RGB);
    triangle(7, 45, 35, 100, 45, 60, framebuffer, red);
    triangle(120, 35, 90, 5, 45, 110, framebuffer, white);
    triangle(115, 83, 80, 90, 85, 120, framebuffer, green);
    framebuffer.write_tga_file("framebuffer.tga");
    return 0;
}

// int main(int argc, char **argv)
// {
//     TGAImage framebuffer(width, height, TGAImage::RGB);

//     Model model("obj/diablo3_pose/diablo3_pose.obj");

//     for (int i = 0; i < model.nfaces(); i++)
//     {
//         auto [ax, ay] = project(model.vert(i, 0));
//         auto [bx, by] = project(model.vert(i, 1));
//         auto [cx, cy] = project(model.vert(i, 2));
//         line(ax, ay, bx, by, framebuffer, red);
//         line(bx, by, cx, cy, framebuffer, red);
//         line(ax, ay, cx, cy, framebuffer, red);
//     }

//     for (int i = 0; i < model.nverts(); i++)
//     {
//         auto [ax, ay] = project(model.vert(i));
//         framebuffer.set(ax, ay, white);
//     }

//     framebuffer.write_tga_file("framebuffer.tga");
//     return 0;
// }
