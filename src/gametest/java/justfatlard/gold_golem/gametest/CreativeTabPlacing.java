package justfatlard.gold_golem.gametest;

import justfatlard.gold_golem.GoldGolems;
import justfatlard.pandorical.gametest.CreativePlacing;
import justfatlard.pandorical.gametest.Smoke;
import net.fabricmc.fabric.api.client.gametest.v1.FabricClientGameTest;
import net.fabricmc.fabric.api.client.gametest.v1.context.ClientGameTestContext;
import net.minecraft.world.item.CreativeModeTabs;
import net.minecraft.world.item.Items;

/**
 * The gold golem egg sits among vanilla's golems in Spawn Eggs, at its alphabetical spot between
 * the copper and iron ones.
 */
public final class CreativeTabPlacing implements FabricClientGameTest {
	private static final String MOD_ID = "gold-golem-justfatlard";

	@Override
	public void runTest(ClientGameTestContext context) {
		Smoke.run(context, MOD_ID, session -> CreativePlacing.check(session, MOD_ID)
			.after(CreativeModeTabs.SPAWN_EGGS, Items.COPPER_GOLEM_SPAWN_EGG, GoldGolems.SPAWN_EGG)
			.verify());
		System.out.println("[gold-golem test] PASSED CreativeTabPlacing");
	}
}
