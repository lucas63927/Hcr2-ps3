/* Teste no PC: simula o jogo sem janela e grava frames PPM. Uso: host_test <saida_dir> */
#include "../source/game.h"
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
static uint32_t fb[SCR_W * SCR_H];
static void dump(const char *dir, const char *name) {
    char p[256]; snprintf(p, sizeof p, "%s/%s.ppm", dir, name);
    FILE *f = fopen(p, "wb"); fprintf(f, "P6\n%d %d\n255\n", SCR_W, SCR_H);
    for (int i = 0; i < SCR_W * SCR_H; i++) { unsigned char c[3] = { fb[i] >> 16, fb[i] >> 8, fb[i] }; fwrite(c, 1, 3, f); }
    fclose(f);
}
int main(int argc, char **argv) {
    const char *dir = argc > 1 ? argv[1] : ".";
    game_init();
    Input in = { 0, 0, 0 };
    for (int i = 0; i < 90; i++) game_update(1 / 60.f, &in);
    game_render(fb); dump(dir, "title");
    in.confirm = 1; game_update(1 / 60.f, &in); in.confirm = 0;
    int shot = 0; 
    for (int f = 0; f < 60 * 80 && game_state() == 1; f++) {
        float ang = game_car_angle();
        in.gas = 1; in.brake = 0;
        if (ang < -1.0f) { in.gas = 0; in.brake = 1; }  /* wheelie demais: inclinar p/ frente */
        if (argc > 2) { in.brake = 0; in.gas = 1; }       /* modo: so acelerar */
        game_update(1 / 60.f, &in);
        if (f % 300 == 0) printf("t=%4.1fs dist=%6.1fm coins=%d fuel=%5.1f ang=%5.2f\n", f / 60.f, game_distance_m(), game_coins(), game_fuel(), ang);
        if (f == 600 || f == 1500 || f == 2400) { game_render(fb); char n[16]; snprintf(n, 16, "play%d", shot++); dump(dir, n); }
        if (!isfinite(game_car_angle())) { printf("NaN!\n"); return 1; }
    }
    for (int i = 0; i < 150 && game_state() != 2; i++) game_update(1 / 60.f, &in);
    for (int i = 0; i < 40; i++) game_update(1 / 60.f, &(Input){0,0,0});
    game_render(fb); dump(dir, "over");
    printf("FIM state=%d dist=%.1fm coins=%d\n", game_state(), game_distance_m(), game_coins());
    return 0;
}
