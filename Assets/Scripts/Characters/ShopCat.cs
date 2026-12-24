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
        const float Speed = 1.1f, TurnSpeed = 420f, PetRange = 0.95f;
        /// <summary>Höhe der Liegefläche des Sitzsacks.</summary>
        const float BeanBagHeight = 0.42f;

        enum Pose { Walk, Sit, Sleep }

        Pose pose = Pose.Sit;
        float timer = 3f, stride;
        List<Vector2Int> path;
        int pathIndex;
        DecoItem bed;
        Vector2 facing = Vector2.down, targetFacing = Vector2.down;

        readonly GameObject[] models = new GameObject[3];
        readonly Transform[] legs = new Transform[4];
        readonly Quaternion[] legRest = new Quaternion[4];
        Transform tail;
        Quaternion tailRest;

        static GameManager Game => GameManager.Instance;

        public string Speech => Time.time < speechUntil ? speech : null;
        string speech;
        float speechUntil;

        void Awake()
        {
            string[] keys = { "cat", "catSit", "catSleep" };
            for (int i = 0; i < keys.Length; i++)
                if (Models3D.Has(keys[i])) models[i] = Models3D.Create(keys[i], transform);
            if (models[0] == null) return;
            for (int i = 0; i < legs.Length; i++)
            {
                legs[i] = models[0].transform.Find("leg" + i);
                if (legs[i] != null) legRest[i] = legs[i].localRotation;
            }
            tail = models[0].transform.Find("tail");
            if (tail != null) tailRest = tail.localRotation;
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
            targetFacing = Vector2.down;
        }

        void Walk()
        {
            if (pathIndex >= path.Count)
            {
                if (bed != null && Game.Decos.Contains(bed)) transform.position = ShopGrid.CellToWorld(bed.Cell);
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
            stride += Speed * Time.deltaTime * 11f;
            if (step.magnitude < 0.02f) pathIndex++;
        }

        void Show()
        {
            float turn = Mathf.Clamp(Vector2.SignedAngle(facing, targetFacing), -TurnSpeed * Time.deltaTime, TurnSpeed * Time.deltaTime);
            facing = ((Vector2)(Quaternion.Euler(0f, 0f, turn) * facing)).normalized;
            transform.rotation = Models3D.Facing(facing);
            for (int i = 0; i < models.Length; i++)
                if (models[i] != null && models[i].activeSelf != (i == (int)pose)) models[i].SetActive(i == (int)pose);

            // Schrittfolge über Kreuz; das X des Modells ist die Querachse.
            for (int i = 0; i < legs.Length; i++)
                if (legs[i] != null) legs[i].localRotation = Quaternion.Euler(Mathf.Sin(stride + (i == 0 || i == 3 ? 0f : Mathf.PI)) * 28f, 0f, 0f) * legRest[i];
            if (tail != null) tail.localRotation = Quaternion.Euler(0f, Mathf.Sin(Time.time * 2.4f) * 16f, 0f) * tailRest;

            var resting = models[(int)pose];
            if (resting == null) return;
            bool raised = pose == Pose.Sleep && bed != null && bed.Type == Furniture.Lounge;
            resting.transform.localPosition = new Vector3(0f, raised ? BeanBagHeight : 0f, 0f);
            // Atmen bzw. Schnurren
            float breath = Mathf.Sin(Time.time * (Speech != null ? 26f : 2f)) * (pose == Pose.Walk ? 0f : 0.015f);
            transform.localScale = new Vector3(1f, 1f + breath, 1f);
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
