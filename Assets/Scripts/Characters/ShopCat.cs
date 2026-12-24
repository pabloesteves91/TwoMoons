using System.Collections.Generic;
using UnityEngine;

namespace TwoMoons
{
    /// <summary>
    /// Ladenkatze Luna: streift durch den Laden, setzt sich hin und schläft gern auf Sitzsack oder Teppich.
    /// Mit [E] streicheln. Sie blockiert nichts und niemanden.
    /// </summary>
    public class ShopCat : Interactable
    {
        public const string Name = "Luna";
        const float Speed = 0.8f, TurnSpeed = 420f, PetRange = 0.95f;
        /// <summary>Höhe der Liegefläche des Sitzsacks.</summary>
        const float BeanBagHeight = 0.36f;

        enum Pose { Walk, Sit, Sleep }

        Pose pose = Pose.Sit;
        float timer = 3f;
        List<Vector2Int> path;
        int pathIndex;
        DecoItem bed;
        Vector2 facing = Vector2.down, targetFacing = Vector2.down;

        /// <summary>Das Modell ist so groß wie eine Figur; so reicht sie einem etwas übers Knie.</summary>
        const float Scale = 0.4f;
        /// <summary>Weg in Feldern pro Schleife der Laufbewegung (gemessen an den Pfoten).</summary>
        const float WalkStride = 1.27f * Scale;

        Transform model;
        Animation motion;

        static GameManager Game => GameManager.Instance;

        public string Speech => Time.time < speechUntil ? speech : null;
        string speech;
        float speechUntil;

        void Awake()
        {
            if (!Models3D.Has("cat")) return;
            // Eigener Halter: Die Bewegungen dürfen Größe und Platz des Modells selbst setzen.
            model = new GameObject("Modell").transform;
            model.SetParent(transform, false);
            model.localScale = Vector3.one * Scale;
            var cat = Models3D.Create("cat", model);
            var fur = Resources.Load<Texture2D>(Models3D.Folder + "catFur");
            if (fur != null)
                foreach (var renderer in model.GetComponentsInChildren<Renderer>()) renderer.sharedMaterial = Models3D.Textured(fur);
            motion = cat.GetComponent<Animation>();
            if (motion == null) motion = cat.AddComponent<Animation>();
            // Blender stellt den Skelettnamen voran: „Kitty_Bones|Walk“.
            foreach (var clip in Resources.LoadAll<AnimationClip>(Models3D.Folder + "cat"))
            {
                string name = clip.name.Substring(clip.name.LastIndexOf('|') + 1);
                motion.AddClip(clip, name);
                motion[name].wrapMode = WrapMode.Loop;
                if (name == "Walk") motion[name].normalizedSpeed = Speed / WalkStride;
            }
        }

        void Update()
        {
            timer -= Time.deltaTime;
            if (pose == Pose.Walk) Walk();
            else if (timer <= 0f || (bed != null && !Game.Decos.Contains(bed))) ChooseNext();
            Show();
        }

        void ChooseNext()
        {
            // Vom Sitzsack zuerst wieder auf ein freies Feld herunter.
            var cell = ShopGrid.WorldToCell(transform.position);
            bed = null;
            if (!Game.Grid.IsWalkable(cell))
                foreach (var free in Game.Grid.WalkableNeighbours(cell))
                {
                    cell = free;
                    break;
                }

            if (Random.value < 0.4f)
            {
                var beds = Game.Decos.FindAll(d => d.Type == Furniture.Lounge || d.Type == Furniture.Rug);
                if (beds.Count > 0)
                {
                    var wanted = beds[Random.Range(0, beds.Count)];
                    var goals = wanted.Type == Furniture.Rug ? new List<Vector2Int> { wanted.Cell } : new List<Vector2Int>(Game.Grid.WalkableNeighbours(wanted.Cell));
                    if (goals.Count > 0 && StartWalk(cell, goals[0]))
                    {
                        bed = wanted;
                        return;
                    }
                }
            }
            var spot = WorldFactory.FreeFloorCell();
            if (spot == null || !StartWalk(cell, spot.Value)) Rest(Pose.Sit);
        }

        bool StartWalk(Vector2Int from, Vector2Int to)
        {
            path = Game.Grid.FindPath(from, to);
            pathIndex = 0;
            if (path == null) return false;
            path.Insert(0, from);
            pose = Pose.Walk;
            return true;
        }

        void Rest(Pose next)
        {
            pose = next;
            timer = next == Pose.Sleep ? Random.Range(25f, 45f) : Random.Range(5f, 14f);
            // Schlafend liegt der Kopf zur Seite: so gedreht sieht man das Gesicht.
            targetFacing = next == Pose.Sleep ? new Vector2(-1f, -0.3f).normalized : Vector2.down;
        }

        void Walk()
        {
            if (pathIndex >= path.Count)
            {
                if (bed != null && Game.Decos.Contains(bed)) transform.position = ShopGrid.CellToWorld(bed.Cell) + (bed.Type == Furniture.Lounge ? Vector3.down * 0.13f : Vector3.zero);
                Rest(bed != null ? Pose.Sleep : Pose.Sit);
                return;
            }
            // Inzwischen steht etwas im Weg: neu überlegen.
            if (pathIndex > 0 && !Game.Grid.IsWalkable(path[pathIndex]))
            {
                bed = null;
                Rest(Pose.Sit);
                return;
            }
            var target = ShopGrid.CellToWorld(path[pathIndex]);
            var step = (Vector2)(target - transform.position);
            if (step.sqrMagnitude > 0.0001f) targetFacing = step.normalized;
            transform.position = Vector3.MoveTowards(transform.position, target, Speed * Time.deltaTime);
            if (step.magnitude < 0.02f) pathIndex++;
        }

        void Show()
        {
            float turn = Mathf.Clamp(Vector2.SignedAngle(facing, targetFacing), -TurnSpeed * Time.deltaTime, TurnSpeed * Time.deltaTime);
            facing = ((Vector2)(Quaternion.Euler(0f, 0f, turn) * facing)).normalized;
            transform.rotation = Models3D.Facing(facing);
            if (model == null) return;

            string clip = pose == Pose.Walk ? "Walk" : pose == Pose.Sleep ? "Sleeping" : "Sitting";
            if (motion[clip] != null) motion.CrossFade(clip, 0.25f);
            bool raised = pose == Pose.Sleep && bed != null && bed.Type == Furniture.Lounge;
            model.localPosition = new Vector3(0f, raised ? BeanBagHeight : 0f, 0f);
            // Beim Schnurren zittert sie ein wenig.
            transform.localScale = new Vector3(1f, Speech != null ? 1f + Mathf.Sin(Time.time * 26f) * 0.012f : 1f, 1f);
        }

        // ---------- Streicheln ----------

        public override string GetPrompt(PlayerController player) =>
            player.Carried == null && Vector2.Distance(player.transform.position, transform.position) < PetRange ? $"{Name} streicheln" : null;

        public override void Interact(PlayerController player)
        {
            speech = pose == Pose.Sleep ? "Schnurr … zzz" : "Schnurr!";
            speechUntil = Time.time + 2.5f;
            SoundManager.Play(Sfx.Purr);
            if (pose != Pose.Sleep)
            {
                Rest(Pose.Sit);
                targetFacing = ((Vector2)(player.transform.position - transform.position)).normalized;
            }
            Game.CatPetted();
        }
    }
}
