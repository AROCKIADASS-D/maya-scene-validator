import unittest
from scene_validator import check_mesh


class TestMesh(unittest.TestCase):
    def codes(self, faces, counts, path="|plant|ref:Valve_GEO"):
        return [item["code"] for item in check_mesh(path, faces, counts)]

    def test_open_boundary_allowed(self):
        self.assertEqual(self.codes([[0, 1, 2, 3]], [4]), [])

    def test_reports_face_index(self):
        issue = check_mesh("Valve_GEO", [[0, 1, 2, 3, 4]], [5])[0]
        self.assertEqual((issue["code"], issue["component"]), ("NGON", "f[0]"))

    def test_missing_and_partial_uvs(self):
        self.assertEqual(self.codes([[0, 1, 2], [1, 0, 3]], [0, 2]),
                         ["INCOMPLETE_UVS"] * 2)

    def test_three_faces_share_edge_in_both_directions(self):
        self.assertEqual(self.codes([[0, 1, 2], [1, 0, 3], [0, 1, 4]], [3]*3),
                         ["EDGE_OVERUSED"])

    def test_repeated_vertex(self):
        self.assertEqual(self.codes([[1, 2, 1, 3]], [4]), ["INVALID_FACE"])

    def test_empty_and_bad_name(self):
        self.assertEqual(self.codes([], [], "pCube1"), ["NAME_POLICY", "EMPTY_MESH"])

    def test_inconsistent_input(self):
        with self.assertRaises(ValueError):
            self.codes([[0, 1, 2]], [])


if __name__ == "__main__":
    unittest.main()
